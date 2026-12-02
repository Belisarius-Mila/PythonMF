"""Same-origin Cockpit boundary for the fixed Jana classroom, with no tool dispatch."""
import ipaddress
import json
import threading
from urllib.parse import urlsplit

from app.cockpit_frontend import load_frontend_page
from app.french_tutor import FrenchTutor, TutorError

_SERVICE = None
_LOCK = threading.Lock()
POST_PATHS = frozenset("/api/french-tutor/" + name for name in ("start", "answer", "next", "hint", "chat", "abandon", "switch", "start_proposal", "transcribe", "speak"))


def service():
    global _SERVICE
    with _LOCK:
        if _SERVICE is None:
            _SERVICE = FrenchTutor()
        return _SERVICE


def send(handler, data, *, status=200, content_type="application/json; charset=utf-8"):
    raw = json.dumps(data, ensure_ascii=False).encode() if isinstance(data, dict) else data
    handler.send_response(status)
    handler.send_header("Content-Type", content_type)
    handler.send_header("Content-Length", str(len(raw)))
    handler.send_header("Cache-Control", "private, no-store, max-age=0")
    handler.send_header("X-Content-Type-Options", "nosniff")
    handler.send_header("Referrer-Policy", "no-referrer")
    handler.send_header("Permissions-Policy", "microphone=(self), camera=(), geolocation=()")
    handler.send_header("Content-Security-Policy", "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; media-src 'self' blob:; base-uri 'none'; form-action 'none'; frame-ancestors 'self'")
    handler.end_headers()
    handler.wfile.write(raw)


def french_tutor_get_route(parsed, handler, *, tutor=None):
    if parsed.path not in {"/ucitel-francouzstiny", "/ucitel-francouzstiny/"} and not parsed.path.startswith("/api/french-tutor/"):
        return False
    try:
        if parsed.query or parsed.fragment:
            raise TutorError("Neplatný požadavek.")
        if parsed.path in {"/ucitel-francouzstiny", "/ucitel-francouzstiny/"}:
            send(handler, load_frontend_page("french_tutor").encode(), content_type="text/html; charset=utf-8")
        elif parsed.path == "/api/french-tutor/state":
            send(handler, (tutor or service()).state())
        elif parsed.path.startswith("/api/french-tutor/operations/"):
            send(handler, (tutor or service()).operation(parsed.path.removeprefix("/api/french-tutor/operations/")))
        elif parsed.path.startswith("/api/french-tutor/history/"):
            send(handler, (tutor or service()).history_detail(parsed.path.removeprefix("/api/french-tutor/history/")))
        elif parsed.path.startswith("/api/french-tutor/speech/"):
            send(handler, (tutor or service()).speech_bytes(parsed.path.removeprefix("/api/french-tutor/speech/")), content_type="audio/mpeg")
        elif parsed.path.startswith("/api/french-tutor/audio/"):
            send(handler, (tutor or service()).audio_bytes(parsed.path.removeprefix("/api/french-tutor/audio/")), content_type="audio/mpeg")
        else:
            send(handler, {"message": "Nenalezeno."}, status=404)
    except TutorError as exc:
        send(handler, {"message": str(exc)}, status=exc.status)
    except Exception:
        send(handler, {"message": "Učebnu teď nelze načíst. Uložená lekce zůstává zachovaná."}, status=503)
    return True


def french_tutor_post_route(parsed, handler, *, tutor=None):
    if not parsed.path.startswith("/api/french-tutor/"):
        return False
    try:
        origin = urlsplit(handler.headers.get("Origin", ""))
        host = handler.headers.get("Host", "")
        try:
            local = origin.hostname == "localhost" or ipaddress.ip_address(origin.hostname or "").is_loopback
        except ValueError:
            local = False
        if (origin.scheme not in {"http", "https"} or origin.netloc != host or
                origin.path not in {"", "/"} or origin.query or origin.fragment or origin.username or
                (origin.scheme == "http" and not local)):
            send(handler, {"message": "Akci spusť ze stejné zabezpečené učebny."}, status=403)
            return True
        if parsed.path not in POST_PATHS or parsed.query or parsed.fragment:
            raise TutorError("Neplatná akce učitele.")
        data = handler.read_json()
        result = (tutor or service()).action(parsed.path.rsplit("/", 1)[-1], data)
        send(handler, result)
    except TutorError as exc:
        send(handler, {"message": str(exc)}, status=exc.status)
    except (ValueError, TypeError):
        send(handler, {"message": "Požadavek nemá platný formát. Text zůstává zachovaný."}, status=400)
    except Exception:
        send(handler, {"message": "Výsledek není potvrzený. Ověř původní operaci tlačítkem Obnovit stav; znovu ji neposílej."}, status=503)
    return True
