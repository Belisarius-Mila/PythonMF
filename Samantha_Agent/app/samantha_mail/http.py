"""Private Cockpit surface. No ambient browser credentials or public counts."""
import secrets
import threading
import time
from http.server import ThreadingHTTPServer

from app.cockpit_frontend import load_frontend_page
from . import delivery, drafts, pictures, MailError
from .local import redeem
from .service import CONTROLS, MailService

CONFIRM = {"disconnect", "clear", "content", "connect_writer"}
REQUIRES_REF = set(drafts.FIELDS) | set(delivery.FIELDS) | set(pictures.FIELDS) | {"dismiss_review", "open_task"}
PRIVATE_FIELDS = {**drafts.FIELDS, **delivery.FIELDS, **CONTROLS}


class MailRoutes:
    def __init__(self, mail=None, *, clock=time.time):
        self.mail = mail or MailService()
        self.clock = clock
        self.lock = threading.Lock()
        self.token, self.until = "", 0

    def execute(self, payload, token):
        action = payload.get("action")
        if action == "unlock" and set(payload) == {"code", "action"}:
            with self.lock:
                redeem(self.mail.root, payload["code"], self.clock)
                self.mail.salt = secrets.token_bytes(32)
                self.token = secrets.token_urlsafe(32)
                self.until = self.clock() + 900
                self.mail.session_until = self.until
                self.mail.outbox.pending.clear()
                return dict(session=self.token, **self.mail.status())
        with self.lock:
            if (not self.token or self.clock() >= self.until
                    or not secrets.compare_digest(self.token.encode(), token.encode())):
                raise MailError("forbidden")
            if action == "lock":
                self.token = ""
                self.mail.session_until = 0
                self.mail.outbox.pending.clear()
                return {"locked": True}
        if not isinstance(action, str):
            raise MailError("invalid")
        expected = {"action"}
        if action in CONFIRM:
            expected.add("confirm")
            if payload.get("confirm") is not True:
                raise MailError("invalid")
        if action == "open":
            expected.add("ref")
        if action in PRIVATE_FIELDS:
            keys = PRIVATE_FIELDS[action]
            if action in REQUIRES_REF:
                expected.add("ref")
            expected.update(keys)
            if set(payload) != expected or not isinstance(payload.get("ref", ""), str):
                raise MailError("invalid")
            fields = {k: payload[k] for k in keys}
            with self.lock:
                if self.clock() >= self.until or not self.token or self.token != token:
                    raise MailError("forbidden")
                editor = self.mail.command(action, payload.get("ref", ""), fields=fields)
                if self.clock() >= self.until:
                    raise MailError("forbidden")
                return dict(self.mail.status(), **{"editor" if action in drafts.FIELDS else "operation": editor})
        if set(payload) != expected:
            raise MailError("invalid")
        extra = {} if action == "status" else self.mail.command(
            action, payload.get("ref", ""), fields={"confirm":True} if action in CONFIRM else None)
        with self.lock:
            if self.clock() >= self.until or not self.token or self.token != token:
                raise MailError("forbidden")
            return dict(self.mail.status(), detail=extra if action == "open" else None)


class CockpitMailServer(ThreadingHTTPServer):
    def service_actions(self):
        super().service_actions()
        self.RequestHandlerClass.mail_routes.mail.tick()


def local(handler, post):
    host = handler.headers.get_all("Host") or []
    if (handler.client_address[0] != "127.0.0.1" or len(host) != 1
            or host[0] not in {f"127.0.0.1:{handler.server.server_port}", f"localhost:{handler.server.server_port}"}
            or any(key.lower().startswith(("forwarded", "x-forwarded-", "x-real-ip", "tailscale-"))
                   for key in handler.headers)):
        return False
    if not post:
        return True
    return (handler.headers.get_all("Origin") == ["http://" + host[0]]
            and handler.headers.get_all("X-Samantha-Mail") == ["1"]
            and handler.headers.get_content_type() == "application/json"
            and handler.headers.get("Sec-Fetch-Site", "same-origin") == "same-origin")


def mail_route(handler):
    post = handler.command == "POST"
    if not local(handler, post) or handler.path != ("/api/samantha-mail" if post else "/samantha-mail"):
        handler.close_connection = True
        handler.respond_json({"error": "forbidden"}, status=403)
        return
    if not post:
        nonce = secrets.token_urlsafe(20)
        page = load_frontend_page("samantha_mail").replace("{{NONCE}}", nonce)
        data = page.encode()
        handler.send_response(200)
        handler.send_header("Content-Type", "text/html; charset=utf-8")
        handler.send_header("Cache-Control", "private, no-store")
        handler.send_header("Content-Length", str(len(data)))
        handler.send_header("Cross-Origin-Opener-Policy", "same-origin")
        handler.send_header("Content-Security-Policy", "default-src 'none'; frame-ancestors 'none'; "
                            f"script-src 'nonce-{nonce}'; style-src 'nonce-{nonce}'; "
                            "connect-src 'self'; base-uri 'none'; form-action 'none'")
        handler.end_headers()
        handler.wfile.write(data)
        return
    try:
        lengths = handler.headers.get_all("Content-Length") or []
        if len(lengths) != 1 or not lengths[0].isdigit() or int(lengths[0]) > 24576:
            handler.close_connection = True
            raise MailError("invalid")
        payload = handler.read_json()
        if int(lengths[0]) > 1024 and payload.get("action") != "save_draft":
            raise MailError("invalid")
        result = handler.mail_routes.execute(payload, handler.headers.get("X-Mail-Session", ""))
    except MailError as error:
        handler.respond_json({"error": error.code}, status=403 if error.code == "forbidden" else 400)
    except Exception:
        handler.close_connection = True
        handler.respond_json({"error": "storage"}, status=503)
    else:
        handler.respond_json(result)
