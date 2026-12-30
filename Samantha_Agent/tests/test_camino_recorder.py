"""All archives, origins, media and access tokens in this suite are synthetic."""

from __future__ import annotations

import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient

from app.camino_viewer_link import camino_recorder_url
from camino.domain.model import ContractError
from camino.recorder import trial
from camino.recorder.lab import BASE, STATIC, create_lab
from camino.recorder.receiver import Receiver, Rejected, digest, encode
from camino.server.media_store import DEFAULT_CHUNK_BYTES, MediaStoreError
from scripts.cockpit_quality_gate import node_binary

ORIGIN = "https://test.lab.ts.net:8445"


def new_id():
    return str(uuid4())


class RecorderTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.lab = Receiver(self.root)
        self.key = new_id()
        self.trip = new_id()
        self.day = new_id()
        self.items = []
        self.blobs = {}
        self.body = {
            **self.lab.identity(),
            "device": new_id(),
            "manifest": {
                "version": 1,
                "trip": {"id": self.trip, "name": "Synthetic"},
                "day": {"id": self.day, "date": "2026-12-30"},
                "items": self.items,
            },
        }
        self.body.pop("protocol")

    def add(self, kind, value, parent=None):
        data = value.encode() if isinstance(value, str) else value
        n = len(self.items) + 1
        identifier = new_id()
        self.items.append(
            dict(
                id=identifier,
                order=n,
                parent=parent,
                kind=kind,
                at=1798632000000 + n,
                offset=60,
                zone="Europe/Prague",
                location=None,
                origin={"audio": "recording", "text": "typed"}.get(kind, "camera"),
                mime={
                    "audio": "audio/mp4",
                    "video": "video/quicktime",
                    "photo": "image/jpeg",
                    "text": "text/plain",
                }[kind],
                bytes=len(data),
                sha256=digest(data),
                duration=1000 if kind in {"audio", "video"} else None,
                partial=False,
                text=value if kind == "text" else None,
            )
        )
        if kind != "text":
            self.blobs[identifier] = data
        return identifier

    def begin(self):
        return self.lab.handle(self.key, "begin", raw=encode(self.body))

    def action(self, action, **args):
        return self.lab.handle(self.key, action, fingerprint=digest(encode(self.body)), **args)

    def send(self):
        state = self.begin()
        for asset, missing in state["missing"].items():
            for i in missing:
                block = self.blobs[asset][i * DEFAULT_CHUNK_BYTES : (i + 1) * DEFAULT_CHUNK_BYTES]
                self.action("chunk", asset=asset, index=i, raw=block, checksum=digest(block))
        return self.action("verify")

    def test_isolation_configuration_and_static_scope(self):
        owner = secrets.token_urlsafe()
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "existing").touch()
            with self.assertRaises(ContractError):
                Receiver(Path(folder))
        for url in [
            ORIGIN + BASE,
            "",
            "http://test.lab.ts.net:8445" + BASE,
            ORIGIN + BASE + "?token=x",
            "https://a.b.ts.net/camino-record/",
            "https://evil.com:8445" + BASE,
            "https://test.lab.ts.net:8443" + BASE,
            "https://test.lab.ts.net:8444" + BASE,
            ORIGIN + BASE + "\n",
        ]:
            with patch.dict(os.environ, {"CAMINO_RECORDER_LAB_URL": url}):
                self.assertEqual(camino_recorder_url(), url if url == ORIGIN + BASE else "")
        with self.assertRaises(ContractError):
            create_lab(self.lab, "https://example.com", owner)
        app = create_lab(self.lab, ORIGIN, owner)
        client = TestClient(app, base_url=ORIGIN)
        for name in STATIC:
            r = client.get(BASE + name)
            self.assertEqual(r.status_code, 200)
            self.assertNotIn(owner.encode(), r.content)
            self.assertIn("camera=()" if name else "camera=(self)", r.headers["permissions-policy"])
        for path in ["/api/v1/state", "/docs", BASE + "lab-metadata.sqlite", BASE + "../lab-files"]:
            self.assertEqual(client.get(path).status_code, 404)
        self.assertEqual(client.get(BASE + "api/identity").status_code, 401)
        self.assertEqual(
            client.put(
                BASE + "api/batch/" + self.key,
                headers={"Authorization": "Bearer " + owner, "Origin": "https://other.invalid"},
                content=b"x",
            ).status_code,
            403,
        )

    def test_trial_owner_only_expiry_and_private_receipt(self):
        owner = secrets.token_urlsafe(24)
        plan = {"origin": ORIGIN, "login": "owner@example.test"}
        lease = {"enabled": False, "until": trial.time.time() + 60}
        app = trial._trial_app(self.lab, plan, owner, trial.WEB, lease)
        client = TestClient(app, base_url=ORIGIN)
        identity = BASE + "api/identity"
        self.assertEqual(client.get(BASE).status_code, 403)
        client.headers.update({"Authorization": "Bearer " + owner, "Tailscale-User-Login": "other"})
        self.assertEqual(client.get(identity).status_code, 403)
        client.headers.update({"Tailscale-User-Login": plan["login"], "Origin": ORIGIN})
        self.assertEqual(client.get("/viewer/projects").status_code, 404)
        self.assertEqual(client.get(identity, headers={"Host": "invalid"}).status_code, 403)
        self.assertEqual(client.get(identity, headers={"Authorization": "Bearer invalid"}).status_code, 401)
        self.assertEqual(client.get(identity).json(), self.lab.identity())
        self.add("text", "Pouze zkouška.")
        data = encode(self.body)
        path = BASE + "api/batch/" + self.key
        self.assertEqual(client.put(path, content=data).status_code, 403)
        lease["enabled"] = True
        self.assertEqual(client.put(path, content=data).json()["state"], "waiting")
        proof = client.post(path + "/verify", headers={"X-Camino-Manifest": digest(data)}).json()
        self.assertEqual((proof["state"], proof["count"]), ("verified", 1))
        lease["until"] = 0
        self.assertEqual(client.get(identity).status_code, 404)

    def test_trial_serves_one_exact_temporary_route_and_never_replaces_a_port(self):
        before = {"TCP": {"8443": {"HTTPS": True}}, "Web": {"test.lab.ts.net:8443": {}}}
        plan = {"origin": ORIGIN, "baseline": digest(encode(before))}
        own = {
            "TCP": {"8445": {"HTTPS": True}},
            "Web": {"test.lab.ts.net:8445": {"Handlers": {"/": {"Proxy": "http://127.0.0.1:8786"}}}},
        }
        routes = {**before, "Foreground": {"session": own}}
        self.assertTrue(trial._ours(routes, plan))
        self.assertFalse(trial._ours({**routes, "Web": {}}, plan))
        self.assertFalse(trial._ours({**routes, "Foreground": {"a": own, "b": own}}, plan))
        self.assertFalse(trial._ours({**routes, "AllowFunnel": {"host": True}}, plan))
        self.assertFalse(trial._ours(before, plan))
        with patch.object(trial, "_query", side_effect=[before, routes, routes, routes]) as read:
            self.assertEqual(trial._routes(starting=plan), routes)
            self.assertEqual(read.call_count, 4)
        for samples in (
            [before, routes, before, before],
            [before, routes, routes, before],
            [before, {**routes, "AllowFunnel": {"host": True}}],
            [before, {**routes, "Web": {}}],
            [routes, before],
        ):
            with patch.object(trial, "_query", side_effect=samples), self.assertRaises(ValueError):
                trial._routes(starting=plan)
        with patch.object(trial, "_query", side_effect=[before, routes]), self.assertRaises(ValueError):
            trial._routes()
        with patch.object(trial, "_query", return_value={"AllowFunnel": {"host": True}}):
            with self.assertRaises(ValueError):
                trial._routes()
        with self.assertRaises(ValueError):
            trial.activate("trial-fake", expected_plan="fake", confirmation="OK")
        with self.assertRaises(ValueError):
            trial.status("../invalid")

    def test_trial_approval_bound_to_original_plan_and_not_replayed(self):
        with patch.object(trial, "ROOT", self.root.resolve() / "private"):
            trial.ROOT.mkdir(mode=0o700)
            run = "trial-local"
            path = trial._path(run)
            path.mkdir(mode=0o700)
            plan = {"origin": ORIGIN, "nonce": "test"}
            trial.atomic_create_bytes(path / "plan.json", encode(plan))
            args = {"expected_plan": digest(encode(plan)), "confirmation": trial.CONFIRMATION}
            local = {"phase": "local", "approval_recorded": False, "loopback": True}
            with (
                patch.object(trial, "status", return_value=local),
                patch.object(trial, "_network") as network,
            ):
                network.return_value = {"origin": "https://other.example.ts.net:8445"}
                with self.assertRaises(ValueError):
                    trial.activate(run, **args)
                self.assertFalse((path / "approval.json").exists())
                network.return_value = {"origin": ORIGIN}
                with patch.object(trial, "_await", return_value=local) as wait:
                    trial.activate(run, **args)
                    original = (path / "approval.json").read_bytes()
                    local["approval_recorded"] = True
                    trial.activate(run, **args)
                    self.assertEqual(wait.call_count, 1)
                    self.assertEqual((path / "approval.json").read_bytes(), original)

    def test_trial_fixed_deadline_never_extends_or_reopens(self):
        with patch.object(trial.time, "time", return_value=1000):
            self.assertEqual(trial._deadline({}), 1000 + trial.DAY)
            self.assertEqual(trial._deadline({"not_after": 1000 + 2 * trial.DAY}), 1000 + trial.DAY)
            for value in (999, 1000, True, "1001", 1001.1):
                with self.assertRaises(ValueError):
                    trial._deadline({"not_after": value})
        with patch.object(trial, "ROOT", self.root.resolve() / "private"):
            trial.ROOT.mkdir(mode=0o700)
            run = "trial-local"
            path = trial._path(run)
            path.mkdir(mode=0o700)
            plan = {"origin": ORIGIN, "not_after": 1000, "baseline": digest(encode({}))}
            trial.atomic_create_bytes(path / "plan.json", encode(plan))
            with self.assertRaisesRegex(ValueError, "Different trial deadline"):
                trial.prepare(run, not_after=1001)
            with patch.object(trial, "status", return_value={"approval_recorded": False}):
                with self.assertRaisesRegex(ValueError, "expired"):
                    trial.activate(run, expected_plan=digest(encode(plan)), confirmation=trial.CONFIRMATION)
            self.assertFalse((path / "approval.json").exists())
            with patch.object(trial, "_serve") as serve:
                trial._worker(run)
                serve.assert_not_called()
            with (
                patch.object(trial, "_routes", return_value={}),
                patch.object(trial, "_ours", return_value=True),
            ):
                state = trial.status(run)
            self.assertEqual(state["phase"], "failed")
            self.assertFalse(state["route_verified"])

    def test_trial_worker_closes_only_its_foreground_session_on_failed_https(self):
        run = "trial-local"
        limit = int(trial.time.time()) + 600
        plan = {
            "origin": ORIGIN,
            "login": "owner@example.test",
            "baseline": digest(encode({})),
            "not_after": limit,
        }
        with patch.object(trial, "ROOT", self.root.resolve() / "private"):
            trial.ROOT.mkdir(mode=0o700)
            path = trial._path(run)
            path.mkdir(mode=0o700)
            (path / "archive").mkdir(mode=0o700)
            trial.atomic_create_bytes(path / "plan.json", encode(plan))
            trial.atomic_create_bytes(
                path / "approval.json",
                encode(
                    {
                        "plan": digest(encode(plan)),
                        "expires": trial.time.time() + 60,
                    }
                ),
            )
            with (
                patch.object(trial, "_network", return_value=plan),
                patch.object(trial, "_routes", return_value={}),
                patch.object(trial, "_ours", return_value=True),
                patch.object(trial, "PORT", 0),
                patch.object(trial, "_probe") as probe,
                patch.object(trial, "_serve") as serve,
            ):
                observed = []

                def verify_limit(*args, remote):
                    if remote:
                        observed.append(trial._load(path / "status.json")["until"])
                        raise ValueError("unverified HTTPS")

                probe.side_effect = verify_limit
                serve.return_value.poll.return_value = None
                trial._worker(run)
                self.assertEqual(observed, [limit])
                serve.assert_called_once_with()
                serve.return_value.terminate.assert_called_once_with()
                self.assertEqual(trial._load(path / "status.json")["stage"], "https")
                self.assertFalse((path / trial.CARD).exists())
                self.assertTrue((path / "archive" / "recorder.sqlite").exists())

    def test_resume_only_missing_lost_ack_and_separate_film(self):
        first = b"a" * DEFAULT_CHUNK_BYTES
        v = self.add("video", first + b"end")
        self.add("text", "Jedna", v)
        self.add("text", "Dvě", v)
        self.assertEqual(self.begin()["state"], "waiting")
        with self.assertRaises(Rejected):
            self.action("chunk", asset=v, index=0, raw=first, checksum=digest(b"wrong"))
        self.action("chunk", asset=v, index=0, raw=first, checksum=digest(first))
        with self.assertRaises(Rejected):
            self.action("verify")
        self.lab = Receiver(self.root)
        self.assertEqual(self.action("status")["missing"], {v: [1]})
        self.action("chunk", asset=v, index=1, raw=b"end", checksum=digest(b"end"))
        self.assertEqual(self.action("status")["state"], "waiting")
        receipt = self.action("verify")
        self.assertIsNone(receipt["closed"])
        self.assertEqual(receipt["state"], "verified")
        self.lab = Receiver(self.root)
        self.assertEqual(receipt, self.action("status"))
        self.assertEqual(self.lab.media.verified_source(v).read_bytes(), self.blobs[v])
        project = self.action("close")["closed"]
        self.assertEqual(project["shot_count"], 1)
        self.assertTrue(self.lab.film.status(project["project_id"])["valid"])
        self.assertEqual(self.action("close")["closed"], project)
        self.assertEqual(self.lab.meta.viewer_projects(), [])
        self.lab.meta.set_viewer_permission(self.trip, enabled=True)
        self.assertEqual(self.lab.meta.viewer_snapshot(self.trip)["moments"][0]["text"], "Jedna\n\nDvě")

    def test_manifest_binds_id_device_order_privacy_and_monotonic_day(self):
        photo = self.add("photo", b"fixture")
        self.send()
        old_id = self.key
        self.add("text", "Později", photo)
        with self.assertRaises(Rejected):
            self.begin()
        self.key = new_id()
        with patch.dict(self.body, device=new_id()), self.assertRaisesRegex(Rejected, "writer_mismatch"):
            self.begin()
        with patch.dict(self.body, epoch=new_id()), self.assertRaisesRegex(Rejected, "different_archive"):
            self.begin()
        for changes in (
            dict(parent=new_id()),
            dict(order=1),
            dict(privacy="owner_only"),
            dict(hidden=True),
            dict(text="nový"),
        ):
            with patch.dict(self.items[-1], **changes), self.assertRaises(ContractError):
                self.begin()
        self.assertEqual(self.begin()["missing"], {photo: []})
        self.assertEqual(self.action("verify")["count"], 2)
        with self.assertRaises(Rejected):
            self.lab.handle(old_id, "close", fingerprint="x")
        self.key = new_id()
        self.items.pop()
        with self.assertRaises(Rejected):
            self.begin()

    def test_substituted_file_or_extra_metadata_invalidates_proof(self):
        p = self.add("photo", b"fixture")
        self.send()
        original = self.lab.media.verified_source(p)
        original.write_bytes(b"changed")
        for action in ("close", "status"):
            with self.assertRaises((Rejected, MediaStoreError)):
                self.action(action)

    def test_projector_cannot_reclassify_private_hidden_or_unknown(self):
        p = self.add("photo", b"pixels")
        self.add("text", "Synthetic comment", p)
        self.send()
        self.lab.meta.set_viewer_permission(self.trip, enabled=True)
        source = self.lab.meta.moment(p)
        for patch_fields in (dict(privacy="owner_only"), dict(privacy="unknown"), dict(hidden=True)):
            with self.lab.meta._connection() as con:
                con.execute(
                    "UPDATE moments SET body=? WHERE id=?", (json.dumps({**source, **patch_fields}), p)
                )
            self.assertEqual(self.lab.meta.viewer_snapshot(self.trip)["moments"], [])
            with self.assertRaises(Rejected):
                self.action("close")

    def test_incomplete_recording_not_accepted_as_complete_film(self):
        photo = self.add("photo", b"fixture")
        self.add("audio", b"partial", photo)
        self.items[-1]["partial"] = True
        self.send()
        self.lab.meta.set_viewer_permission(self.trip, enabled=True)
        self.assertTrue(
            self.lab.meta.viewer_snapshot(self.trip)["moments"][0]["audio_layouts"][0]["missing_tail"]
        )
        with self.assertRaisesRegex(Rejected, "incomplete"):
            self.action("close")

    def test_reader_grant_and_revocation(self):
        self.add("text", "Synthetic Diary")
        self.begin()
        owner, reader = secrets.token_urlsafe(), secrets.token_urlsafe()
        app = create_lab(self.lab, ORIGIN, owner)
        viewer = app.state.viewer
        viewer.tokens.add(reader, label="synthetic")
        client = TestClient(app, base_url=ORIGIN)
        page = "/viewer/projects/" + self.trip + "/days/2026-12-30"
        auth = ("jana", reader)
        self.assertEqual(client.get(page, auth=auth).status_code, 404)
        self.assertEqual(client.get(page, headers={"Authorization": "Bearer " + owner}).status_code, 401)
        self.assertEqual(client.get(BASE + "api/identity", auth=auth).status_code, 401)
        self.assertEqual(
            client.put(BASE + "api/batch/" + self.key, auth=auth, content=b"{}").status_code, 401
        )
        self.lab.meta.set_viewer_permission(self.trip, enabled=True)
        self.assertEqual(client.get(page, auth=auth).status_code, 404)
        self.action("verify")
        response = client.get(page, auth=auth)
        self.assertIn("Synthetic Diary", response.text)
        self.assertIn("microphone=()", response.headers["permissions-policy"])
        self.lab.meta.set_viewer_permission(self.trip, enabled=False)
        self.assertEqual(client.get(page, auth=auth).status_code, 404)

    @unittest.skipUnless(shutil.which("ffmpeg"), "requires local ffmpeg")
    def test_viewer_derivatives_and_closed_day_real_containers(self):
        def generate(source, *opts):
            return subprocess.check_output(
                ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", source, "-t", "1", *opts, "pipe:1"], timeout=30
            )

        frame = "testsrc2=s=160x120:r=12"
        p = self.add("photo", generate(frame, "-frames:v", "1", "-c:v", "mjpeg", "-f", "image2pipe"))
        self.add(
            "audio",
            generate(
                "anullsrc=r=44100:cl=mono",
                "-c:a",
                "aac",
                "-movflags",
                "frag_keyframe+empty_moov",
                "-f",
                "mp4",
            ),
            p,
        )
        self.add(
            "video", generate(frame, "-c:v", "libx264", "-movflags", "frag_keyframe+empty_moov", "-f", "mov")
        )
        self.send()
        viewer = create_lab(self.lab, ORIGIN, secrets.token_urlsafe()).state.viewer
        self.assertEqual(viewer.build_pending(), {"ready": 0, "waiting": 0})
        self.lab.meta.set_viewer_permission(self.trip, enabled=True)
        self.assertEqual(viewer.build_pending(), {"ready": 3, "waiting": 0})
        for asset, data in self.blobs.items():
            self.assertEqual(self.lab.media.verified_source(asset).read_bytes(), data)
            for path in viewer.copies.ready(self.lab.meta.asset(asset)).values():
                subprocess.run(
                    ["ffmpeg", "-v", "error", "-xerror", "-i", str(path), "-f", "null", "-"],
                    check=True,
                    timeout=30,
                )
        closed = self.action("close")["closed"]
        self.assertEqual((closed["shot_count"], closed["voice_choice_count"]), (2, 1))

    def test_node_contract(self):
        result = subprocess.run(
            [node_binary(), "--test", "tests/camino_recorder.test.cjs"],
            capture_output=True,
            text=True,
            timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
