"""Loopback-only human controls and explicit, accepted native sending."""
import ipaddress
import json
from urllib.parse import urlsplit, quote

from app.cockpit_frontend import load_frontend_page
from app.personal_connector import ConnectorError, PersonalConnector
from app.personal_connector_whatsapp import PersonalWhatsApp


POST_PATHS = frozenset({
    '/api/personal-connector/control', '/api/personal-connector/photos',
    '/api/personal-connector/whatsapp/contact', '/api/personal-connector/whatsapp/contact-disable',
    '/api/personal-connector/whatsapp/prepare', '/api/personal-connector/whatsapp/confirm',
    '/api/personal-connector/whatsapp/cancel', '/api/personal-connector/whatsapp/attachment',
    '/api/personal-connector/whatsapp/send',
    '/api/personal-connector/whatsapp/preview-photo',
})


def service():
    return PersonalConnector()


def _loopback(value):
    try:
        return ipaddress.ip_address(value).is_loopback
    except ValueError:
        return False


def _local_client(handler):
    host = urlsplit('http://' + handler.headers.get('Host', '')).hostname
    proxy_headers = ('Forwarded','X-Forwarded-For','X-Real-IP','X-Forwarded-Host',
                     'X-Forwarded-Proto','Tailscale-User-Login','Tailscale-User-Name')
    return (_loopback(handler.client_address[0]) and host in {'localhost','127.0.0.1','::1'}
            and not any(handler.headers.get(key) for key in proxy_headers))


def _send(handler, data, status=200, *, html=False, filename=None):
    raw = data if filename else (data.encode() if html else json.dumps(data, ensure_ascii=False).encode())
    handler.send_response(status)
    handler.send_header('Content-Type', 'application/octet-stream' if filename else ('text/html; charset=utf-8' if html else 'application/json; charset=utf-8'))
    if filename:
        handler.send_header('Content-Disposition', "attachment; filename*=UTF-8''" + quote(filename, safe=''))
    handler.send_header('Content-Length', str(len(raw)))
    handler.send_header('Cache-Control', 'private, no-store')
    handler.send_header('X-Content-Type-Options', 'nosniff')
    handler.send_header('Content-Security-Policy', "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
    handler.end_headers()
    handler.wfile.write(raw)


def connector_get_route(parsed, handler, *, connector=None):
    if parsed.path not in {'/personal-connector', '/api/personal-connector/status'} and not parsed.path.startswith('/api/personal-connector/whatsapp/'):
        return False
    try:
        if parsed.query or parsed.fragment:
            raise ConnectorError('INVALID_ARGUMENTS', 'Neplatný požadavek.')
        if parsed.path == '/personal-connector':
            _send(handler, load_frontend_page('personal_connector'), html=True)
        elif parsed.path == '/api/personal-connector/status':
            _send(handler, (connector or service()).status())
        else:
            if not _local_client(handler):
                _send(handler, {'error':'FORBIDDEN','message':'Otevři místní konektor na Macu přes localhost.'}, 403)
                return True
            whatsapp = PersonalWhatsApp(connector or service())
            suffix = parsed.path.removeprefix('/api/personal-connector/whatsapp/')
            if suffix == 'state':
                from app.personal_connector_send import PersonalWhatsAppSender
                transport = PersonalWhatsAppSender(whatsapp).transport
                auto_text = transport.available(text_only=True,extra=['autonomous'])
                result = {**whatsapp.state(), 'native_sender_ready': transport.available(),
                          'native_text_ready': transport.available(text_only=True),
                          'auto_text_ready': auto_text,
                          'autonomous_ready': auto_text or transport.available(extra=['autonomous'])}
            elif suffix.startswith('drafts/'):
                from app.personal_connector_policy import required
                from app.personal_connector_send import NativeWhatsAppTransport
                result = whatsapp.preview(suffix.removeprefix('drafts/'))
                extra = required(result['text'],result['attachments']) - {'text','photo'}
                if result['recipient'].get('kind') == 'group':
                    extra.add('group')
                result['native_ready'] = NativeWhatsAppTransport(whatsapp.connector.private_root).available(
                    text_only=not result['attachments'], extra=sorted(extra))
            elif suffix == 'pending':
                result = {'drafts':whatsapp.pending_drafts()}
            elif suffix.startswith('sends/'):
                from app.personal_connector_send import PersonalWhatsAppSender
                result = PersonalWhatsAppSender(whatsapp).status(suffix.removeprefix('sends/'))
            elif suffix.startswith('operations/'):
                result = whatsapp.operation_status(suffix.removeprefix('operations/'))
            else:
                raise ConnectorError('NOT_FOUND', 'Nenalezeno.')
            _send(handler, result)
    except ConnectorError as exc:
        _send(handler, {'error':exc.code,'message':str(exc)}, 400)
    except Exception:
        _send(handler, {'error': 'UNAVAILABLE', 'message': 'Stav konektoru nelze bezpečně načíst.'}, 503)
    return True


def connector_post_route(parsed, handler, *, connector=None):
    if parsed.path not in POST_PATHS:
        return False
    try:
        origin = urlsplit(handler.headers.get('Origin', ''))
        # Human folder permissions can only be changed on this Mac, with a
        # matching loopback Host/Origin. Forwarded headers confer no authority.
        if (not _local_client(handler) or origin.scheme not in {'http', 'https'}
                or origin.hostname not in {'localhost', '127.0.0.1', '::1'}
                or origin.netloc != handler.headers.get('Host') or origin.username
                or origin.path not in {'', '/'} or origin.query or origin.fragment):
            _send(handler, {'error': 'FORBIDDEN', 'message': 'Otevři konektor přímo na Macu přes localhost.'}, 403)
            return True
        if parsed.query or parsed.fragment:
            raise ConnectorError('INVALID_ARGUMENTS', 'Neplatný požadavek.')
        data = handler.read_json()
        selected = connector or service()
        if parsed.path.startswith('/api/personal-connector/whatsapp/'):
            whatsapp = PersonalWhatsApp(selected)
            suffix = parsed.path.rsplit('/',1)[-1]
            if suffix == 'contact': result = whatsapp.pair_contact(data)
            elif suffix == 'contact-disable': result = whatsapp.deactivate_contact(data)
            elif suffix == 'prepare':
                if not isinstance(data,dict) or set(data) != {'contact_id','text','file_ids','request_id'}:
                    raise ConnectorError('INVALID_ARGUMENTS','Neplatný návrh WhatsAppu.')
                result = whatsapp.prepare(**data)
            elif suffix == 'confirm': result = whatsapp.confirm(data)
            elif suffix == 'preview-photo': result = whatsapp.preview_photo(data)
            elif suffix == 'send':
                from app.personal_connector_send import PersonalWhatsAppSender
                result = PersonalWhatsAppSender(whatsapp).confirm_send(data)
            elif suffix == 'cancel': result = whatsapp.cancel(data)
            elif suffix == 'attachment':
                filename, raw = whatsapp.attachment(data)
                _send(handler, raw, filename=filename)
                return True
        elif parsed.path.endswith('/control'):
            if data == {'action':'list_search_groups'}:
                from app.personal_connector_search import group_options
                result = group_options(selected)
            elif isinstance(data, dict) and data.get('action') == 'wa_check_self':
                from app.personal_connector_send import PersonalWhatsAppSender
                result = PersonalWhatsAppSender(PersonalWhatsApp(selected)).check_self(data)
            elif isinstance(data, dict) and data.get('action') in ('wa_permission','wa_master','wa_directory'):
                from app.personal_connector_policy import control
                result = control(PersonalWhatsApp(selected),data)
            elif isinstance(data, dict) and data.get('action') == 'history_diagnostics':
                from app.personal_connector_history import diagnose
                result = diagnose(selected, data)
            elif isinstance(data, dict) and data.get('action') in ('archive_plan','archive_import','archive_analyze'):
                from app.personal_connector_archive import archive_control
                result = archive_control(selected, data)
            elif isinstance(data, dict) and data.get('action') in (
                    'enable_search', 'disable_search', 'enable_group_search', 'disable_group_search',
                    'enable_media_search', 'disable_media_search'):
                from app.personal_connector_search import control_search
                result = control_search(selected, data)
            else:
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
