"""One browser consent, one short-lived loopback callback, no request logging."""
import base64
import hashlib
import secrets
import select
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlencode, urlsplit

from . import MailError, SCOPE


def authorization_url(client_id, redirect, verifier, state, *, scope=SCOPE):
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    return "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode({
        "client_id": client_id, "redirect_uri": redirect, "response_type": "code",
        "scope": scope, "access_type": "offline", "prompt": "select_account consent",
        "code_challenge": challenge, "code_challenge_method": "S256", "state": state,
    })


def validate_callback(path, state, deadline):
    url = urlsplit(path)
    params = parse_qs(url.query, keep_blank_values=True, max_num_fields=24)
    if (time.monotonic() >= deadline or url.path != "/callback" or url.netloc or url.scheme
            or url.fragment or len(params.get("state", [])) != 1
            or not secrets.compare_digest(params["state"][0].encode(), state.encode())):
        raise MailError("state")
    if "error" in params or len(params.get("code", [])) != 1 or not params["code"][0]:
        raise MailError("consent")
    return params["code"][0]


def authorize(client_id, cancelled, opener=webbrowser.open, *, scope=SCOPE):
    verifier, state = secrets.token_urlsafe(64), secrets.token_urlsafe(32)
    deadline = time.monotonic() + 180
    result = {"error": "state"}

    class Callback(BaseHTTPRequestHandler):
        timeout = 3

        def log_message(self, *args):
            pass

        def send_error(self, *args):
            self.close_connection = True

        def do_GET(self):
            if self.headers.get_all("Host") == [authority] and not cancelled():
                try:
                    result["code"] = validate_callback(self.path, state, deadline)
                except MailError as error:
                    result["error"] = error.code
                except ValueError:
                    pass
            self.send_response(200 if "code" in result else 400)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy", "default-src 'none'")
            self.end_headers()
            self.wfile.write("Vrať se do Pošty Samanthy a ověř výsledek připojení.".encode())

    class LocalCallback(HTTPServer):
        def handle_error(self, *args):
            pass

    with LocalCallback(("127.0.0.1", 0), Callback) as server:
        server.timeout = 0.3
        authority = f"127.0.0.1:{server.server_port}"
        redirect = f"http://{authority}/callback"
        if cancelled() or not opener(authorization_url(client_id, redirect, verifier, state, scope=scope)):
            raise MailError("consent")
        while not cancelled() and time.monotonic() < deadline:
            # A timeout isn't a request. Consume at most one TCP connection.
            if select.select([server], [], [], server.timeout)[0]:
                server.handle_request()
                break
    if cancelled():
        raise MailError("cancelled")
    if "code" not in result or time.monotonic() >= deadline:
        raise MailError(result["error"])
    return {"code": result["code"], "code_verifier": verifier,
            "redirect_uri": redirect, "grant_type": "authorization_code"}
