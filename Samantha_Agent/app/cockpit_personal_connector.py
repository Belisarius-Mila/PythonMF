"""Loopback-only human controls. No cloud configuration or sender."""
import ipaddress
import json
from urllib.parse import urlsplit

from app.cockpit_frontend import load_frontend_page
from app.personal_connector import ConnectorError, PersonalConnector


def service():
    return PersonalConnector()


def _loopback(value):
    try:
        return ipaddress.ip_address(value).is_loopback
    except ValueError:
        return False


def _send(handler, data, status=200, *, html=False):
    raw = data.encode() if html else json.dumps(data, ensure_ascii=False).encode()
    handler.send_response(status)
    handler.send_header('Content-Type', 'text/html; charset=utf-8' if html else 'application/json; charset=utf-8')
    handler.send_header('Content-Length', str(len(raw)))
    handler.send_header('Cache-Control', 'private, no-store')
    handler.send_header('X-Content-Type-Options', 'nosniff')
    handler.send_header('Content-Security-Policy', "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
    handler.end_headers()
    handler.wfile.write(raw)


def connector_get_route(parsed, handler, *, connector=None):
    if parsed.path not in {'/personal-connector', '/api/personal-connector/status'}:
        return False
    try:
        if parsed.query or parsed.fragment:
            raise ConnectorError('INVALID_ARGUMENTS', 'Neplatný požadavek.')
        if parsed.path == '/personal-connector':
            _send(handler, load_frontend_page('personal_connector'), html=True)
        else:
            _send(handler, (connector or service()).status())
    except Exception:
        _send(handler, {'error': 'UNAVAILABLE', 'message': 'Stav konektoru nelze bezpečně načíst.'}, 503)
    return True


def connector_post_route(parsed, handler, *, connector=None):
    if parsed.path not in {'/api/personal-connector/control', '/api/personal-connector/photos'}:
        return False
    try:
        origin = urlsplit(handler.headers.get('Origin', ''))
        # Human folder permissions can only be changed on this Mac, with a
        # matching loopback Host/Origin. Forwarded headers confer no authority.
        if (not _loopback(handler.client_address[0]) or origin.scheme not in {'http', 'https'}
                or origin.hostname not in {'localhost', '127.0.0.1', '::1'}
                or origin.netloc != handler.headers.get('Host') or origin.username
                or origin.path not in {'', '/'} or origin.query or origin.fragment):
            _send(handler, {'error': 'FORBIDDEN', 'message': 'Otevři konektor přímo na Macu přes localhost.'}, 403)
            return True
        if parsed.query or parsed.fragment:
            raise ConnectorError('INVALID_ARGUMENTS', 'Neplatný požadavek.')
        data = handler.read_json()
        selected = connector or service()
        if parsed.path.endswith('/control'):
            result = selected.control(data)
        else:
            if not isinstance(data, dict) or set(data) - {'directory_id', 'limit'}:
                raise ConnectorError('INVALID_ARGUMENTS', 'Povoleno je jen directory_id a limit.')
            result = selected.list_latest_photos(**data)
        _send(handler, result)
    except ConnectorError as exc:
        _send(handler, {'error': exc.code, 'message': str(exc)}, 400)
    except Exception:
        _send(handler, {'error': 'UNAVAILABLE', 'message': 'Akce nebyla potvrzena. Obnov stav před dalším krokem.'}, 503)
    return True
