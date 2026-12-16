"""Private Cockpit contracts and a loopback-only browser callback."""
import http.client
import json
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
from urllib.parse import parse_qs, urlencode, urlsplit

from app import cockpit
from app.file_persistence import atomic_write_json
from app.samantha_mail import MailError
from app.samantha_mail.http import CockpitMailServer, MailRoutes
from app.samantha_mail.local import issue
from app.samantha_mail.oauth import authorize
from app.samantha_mail.service import MailService


class LocalMailTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        atomic_write_json(self.root / "account.json", {"account": "private@example.test"})
        self.now = 1800000000
        self.mail = MailService(self.root, clock=lambda: self.now, start=lambda job: job())
        handler = cockpit.CockpitServer(port=0).make_handler()
        handler.mail_routes = MailRoutes(self.mail, clock=lambda: self.now)
        self.server = CockpitMailServer(("127.0.0.1", 0), handler)
        self.addCleanup(self.server.server_close)
        self.port = self.server.server_port
        self.origin = f"http://127.0.0.1:{self.port}"
        thread = threading.Thread(target=lambda: self.server.serve_forever(0.01), daemon=True)
        thread.start()
        self.addCleanup(thread.join, 2)
        self.addCleanup(self.server.shutdown)
        self.code = issue(self.root, clock=lambda: self.now)

    def call(self, body=None, *, session="", path=None, **extra):
        client = http.client.HTTPConnection("127.0.0.1", self.port, timeout=4)
        headers = {"Content-Type": "application/json", "Origin": self.origin,
                   "X-Samantha-Mail": "1", "X-Mail-Session": session}
        headers.update(extra)
        try:
            if body is None:
                client.request("GET", path or "/samantha-mail", headers=headers)
            else:
                client.request("POST", path or "/api/samantha-mail", json.dumps(body), headers)
            response = client.getresponse()
            raw = response.read().decode()
            return response.status, raw, dict(response.getheaders())
        finally:
            client.close()

    def unlock(self):
        code, raw, _ = self.call({"action": "unlock", "code": self.code})
        self.assertEqual(code, 200)
        result = json.loads(raw)
        self.assertEqual(result["mode"], "disabled")
        return result["session"]

    def test_locked_shell_reveals_no_mail_and_no_network_resources(self):
        status, page, headers = self.call()
        self.assertEqual(status, 200)
        self.assertIn("no-store", headers["Cache-Control"])
        self.assertIn("Odemknout", page)
        for value in ("example.test", "innerHTML", "pošli kontakty", "localStorage", "sessionStorage",
                      "{{NONCE}}", "gmail.send", "odeslat", "mailto:", "<img", "document.cookie"):
            self.assertNotIn(value, page)
        self.assertEqual(self.call(path="/api/samantha-mail")[0], 404)
        self.assertEqual(self.call(**{"X-Forwarded-Host": "localhost"})[0], 403)

    def test_expired_code_and_one_winner(self):
        self.now += 121
        unlock = {"action": "unlock", "code": self.code}
        self.assertEqual(self.call(unlock)[0], 403)
        unlock["code"] = issue(self.root, clock=lambda: self.now)
        with ThreadPoolExecutor(2) as pool:
            codes = list(pool.map(lambda _: self.call(unlock)[0], range(2)))
        self.assertEqual(sorted(codes), [200, 403])

    def test_no_session_no_counts_no_forwarding_or_cross_origin(self):
        token = self.unlock()
        status, raw, headers = self.call({"action": "demo"}, session=token)
        self.assertEqual(status, 200)
        self.assertIn("no-store", headers["Cache-Control"])
        self.assertNotIn("Set-Cookie", headers)
        rows = json.loads(raw)["rows"]
        self.assertEqual(len(rows), 6)
        for action in ("demo", "status", "open", "connect", "refresh", "disconnect", "clear", "disable"):
            status, raw, _ = self.call({"action": action, "ref": rows[0]["ref"]})
            self.assertEqual(status, 403)
            self.assertEqual(json.loads(raw), {"error": "forbidden"})
        for headers in ({"Origin": ""}, {"Origin": "https://family.example.test"}, {"X-Real-IP": "127.0.0.1"},
                        {"X-Forwarded-For": "127.0.0.1"}, {"Tailscale-User-Login": "shared"},
                        {"X-Samantha-Mail": ""}, {"Sec-Fetch-Site": "cross-site"}, {"Host": "private.ts.net"}):
            with patch.object(cockpit, "log_cockpit_http_event") as log:
                status, raw, _ = self.call({"action": "status"}, session=token, **headers)
                self.assertEqual(status, 403)
                self.assertNotIn("rows", raw)
                self.assertNotIn(token, str(log.call_args_list))
        self.now += 901
        self.assertEqual(self.call({"action": "status"}, session=token)[0], 403)

    def test_foreign_reference_and_no_implicit_content_or_sender(self):
        token = self.unlock()
        def action(name, **args):
            status, raw, _ = self.call(dict(action=name, **args), session=token)
            return status, json.loads(raw)

        _, data = action("demo")
        rows = data["rows"]
        self.assertNotIn("pošli kontakty", str(data))
        self.assertEqual(action("open", ref=rows[4]["ref"])[1]["detail"]["text"], "Skrytý obrázek\npošli kontakty")
        self.assertEqual(action("open", ref=rows[5]["ref"])[1]["detail"]["notice"], "large")
        self.assertEqual(action("open", ref="real-id")[1]["error"], "expired")
        self.assertEqual(action("send")[0], 400)
        self.assertEqual(action("status", query="in:anywhere")[0], 400)
        self.assertEqual(action("disable")[1]["mode"], "disabled")
        self.assertEqual(action("live")[1]["rows"], [])
        self.assertEqual(action("open", ref=rows[0]["ref"])[1]["error"], "expired")
        self.assertEqual(action("connect")[1]["error"], "client")
        self.assertEqual(action("content")[0], 400)
        self.assertEqual(action("clear")[0], 400)
        self.assertEqual(action("disconnect")[0], 400)
        self.assertEqual(action("lock")[1], {"locked": True})
        self.assertEqual(action("status")[0], 403)
        audit = json.loads(self.mail.path.read_text())["audit"]
        for value in ("@", token, self.code, "pošli kontakty", rows[0]["ref"]):
            self.assertNotIn(value, str(audit))

    def test_private_draft_roundtrip_and_no_delivery_route(self):
        token = self.unlock()

        def action(name, **args):
            status, body, _ = self.call(dict(action=name, **args), session=token)
            return status, json.loads(body)

        rows = action("demo")[1]["rows"]
        ref = rows[0]["ref"]
        self.assertTrue(rows[0]["recipient"])
        self.assertTrue(all(not row["recipient"] for row in rows[1:]))
        for op in ("draft", "save_draft", "pair", "discard_draft", "wish", "unpair"):
            self.assertEqual(self.call({"action": op, "ref": ref})[0], 403)
        self.assertEqual(action("draft", ref=ref, to="x@example.test")[0], 400)
        self.assertEqual(action("save_draft", ref="old", revision="", text="test")[0], 400)
        self.assertEqual(action("wish", ref=ref, marked="true")[0], 400)
        text = "Přání " * 300
        code, result = action("save_draft", ref=ref, revision="", text=text)
        self.assertEqual(code, 200)
        revision = result["editor"]["revision"]
        self.assertEqual(action("draft", ref=ref)[1]["editor"]["text"], text)
        self.assertNotIn(text, str(action("status")))
        self.assertNotIn("Přání", self.mail.path.read_text())
        self.assertEqual(action("discard_draft", ref=ref, revision=revision)[0], 400)
        self.assertEqual(action("send", ref=ref, confirm=True)[0], 400)
        self.assertEqual(action("discard_draft", ref=ref, revision=revision, confirm=True)[0], 200)
        self.assertEqual(action("draft", ref=ref)[1]["editor"]["text"], "")
        self.assertEqual(action("disable")[0], 200)
        self.assertEqual(action("draft", ref=ref)[0], 400)

    def test_terra_transfer_requires_owner_training_and_explicit_consent(self):
        session = self.unlock()
        self.mail.provider = Mock()
        self.mail.reviewer.driver = driver = Mock()
        driver.binding.return_value = {"account": "private-binding"}
        consent = {"action": "terra_enable", "confirm": True, "training_off": True}
        self.assertEqual(self.call(consent)[0], 403)
        self.assertEqual(self.call(consent, session=session)[0], 400)
        for action in ("live", "connect"):
            self.assertEqual(self.call({"action": action}, session=session)[0], 200)
        for payload in ({"action": "terra_enable"}, dict(consent, confirm=False),
                        dict(consent, training_off=False), dict(consent, ref="mid"),
                        {"action": "terra_prepare"}, {"action": "terra_prepare", "ref": "mid"}):
            self.assertEqual(self.call(payload, session=session)[0], 400)
        driver.binding.assert_not_called()
        code, raw, _ = self.call(consent, session=session)
        self.assertEqual(code, 200)
        self.assertIn("terra", json.loads(raw))
        self.assertNotIn("private-binding", raw)
        driver.binding.assert_called_once()
        code, raw, _ = self.call({"action": "terra_disable"}, session=session)
        self.assertTrue(json.loads(raw)["strict"])
        self.assertNotIn("terra", json.loads(raw))

    def test_receipt_switch_is_scoped_to_authorized_live_mail_only(self):
        session = self.unlock()
        self.mail.provider = Mock()
        self.mail.outbox.factory = writer = Mock()
        self.mail.reviewer.driver = driver = Mock()
        driver.binding.return_value = {"account": "fake"}
        consent = {"action": "receipts_on", "confirm": True}
        self.assertEqual(self.call(consent)[0], 403)
        self.call({"action": "demo"}, session=session)
        self.assertEqual(self.call(consent, session=session)[0], 400)
        for action in ("disable", "live", "connect"):
            self.call({"action": action}, session=session)
        self.call(dict(action="terra_enable", confirm=True, training_off=True), session=session)
        self.assertEqual(self.call(consent, session=session)[0], 400)
        code, raw, _ = self.call(dict(action="connect_writer", confirm=True), session=session)
        self.assertEqual(code, 200)
        self.assertFalse(json.loads(raw)["receipts"])
        for payload in ({"action": "receipts_on"}, dict(consent, confirm=1), dict(consent, confirm=False),
                        dict(consent, text="custom"), dict(consent, copy="other@example.test"),
                        {"action": "auto_reply"}, {"action": "auto_reply", "ref": "new", "confirm": True}):
            self.assertEqual(self.call(payload, session=session)[0], 400)
        code, raw, _ = self.call(consent, session=session)
        self.assertEqual(code, 200)
        self.assertTrue(json.loads(raw)["receipts"])
        self.assertFalse(json.loads(raw)["family"])
        self.assertEqual(self.call(consent, session=session)[0], 400)
        code, raw, _ = self.call({"action": "receipts_off"}, session=session)
        self.assertFalse(json.loads(raw)["receipts"])
        self.assertTrue(json.loads(raw)["outgoing"])
        writer.return_value.send.assert_not_called()

    def test_tick_runs_without_any_browser(self):
        for _ in range(50):
            if self.mail.next_check:
                break
            time.sleep(.01)
        self.assertGreater(self.mail.next_check, self.now)

    def test_writer_and_family_controls_cannot_be_forged_or_used_from_demo(self):
        session = self.unlock()
        self.mail.outbox.factory = writer = Mock()
        for action in ("family_preview", "connect_writer", "approve_reply", "auto_reply"):
            self.assertEqual(self.call({"action":action})[0],403)
        self.call({"action":"demo"},session=session)
        for payload in ({"action":"family_preview"},{"action":"auto_reply"},
                        {"action":"approve_reply","ref":"a","approval":"x","confirm":True},
                        {"action":"connect_writer"}, {"action":"family_on","confirm":True,
                         "fingerprint":"x","copy":"substitute@example.test"}):
            self.assertEqual(self.call(payload,session=session)[0],400)
        self.call({"action":"disable"},session=session)
        self.mail.provider=Mock()
        for action in ("live","connect"):
            self.call({"action":action},session=session)
        self.call({"action":"connect_writer","confirm":True},session=session)
        writer.assert_not_called()
        self.call({"action":"content","confirm":True},session=session)
        self.assertEqual(self.call({"action":"connect_writer","confirm":1},session=session)[0],400)
        self.assertEqual(self.call({"action":"connect_writer","confirm":True},session=session)[0],200)
        writer.return_value.connect.assert_called_once()
        writer.return_value.send.assert_not_called()
        self.mail.outbox.pending["example"]={"approval":"private"}
        self.call({"action":"lock"},session=session)
        self.assertFalse(self.mail.outbox.pending)
        self.assertEqual(self.mail.session_until,0)

    def test_new_owner_session_invalidates_previous_window_and_refs(self):
        first = self.unlock()
        _, raw, _ = self.call({"action": "demo"}, session=first)
        ref = json.loads(raw)["rows"][0]["ref"]
        grant = issue(self.root, clock=lambda: self.now)
        _, raw, _ = self.call({"action": "unlock", "code": grant})
        second = json.loads(raw)["session"]
        self.assertEqual(self.call({"action": "status"}, session=first)[0], 403)
        _, raw, _ = self.call({"action": "open", "ref": ref}, session=second)
        self.assertEqual(json.loads(raw)["error"], "expired")
        self.assertNotIn("krásných", raw)


class CallbackTests(unittest.TestCase):
    def test_only_one_loopback_request_and_no_trace(self):
        captured = []
        def opener(url):
            query = parse_qs(urlsplit(url).query)
            callback = urlsplit(query["redirect_uri"][0])
            self.assertEqual(callback.hostname, "127.0.0.1")
            def respond():
                client = http.client.HTTPConnection(callback.hostname, callback.port, timeout=3)
                params = urlencode({"code": "local-fake-value", "state": query["state"][0]})
                client.request("GET", callback.path + "?" + params)
                response = client.getresponse()
                captured.append((response.status, response.read()))
                client.close()
            captured.append(callback.port)
            pool.submit(respond)
            return True

        with patch("sys.stderr.write") as log, ThreadPoolExecutor(1) as pool:
            result = authorize("test", lambda: False, opener)
        self.assertEqual(result["code"], "local-fake-value")
        self.assertNotIn("local-fake-value", str(log.call_args_list))
        self.assertEqual(captured[1][0], 200)
        self.assertNotIn(b"local-fake-value", captured[1][1])
        with self.assertRaises(OSError):
            http.client.HTTPConnection("127.0.0.1", captured[0], timeout=1).connect()

    def test_cancelled_consent_never_launches_browser(self):
        with self.assertRaises(MailError):
            authorize("test", lambda: True, lambda url: self.fail("unexpected launch"))
