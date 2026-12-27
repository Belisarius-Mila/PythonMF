"""Shared-chat HTTP adapter under Cockpit's existing host/origin checks."""
from http import HTTPStatus
from tempfile import TemporaryDirectory
from uuid import uuid4

from app.shared_chat import SharedChat, ChatError
from app.cockpit_frontend import SHARED_CHAT_HTML

CHAT = SharedChat()
_LIBRARIAN_ROOT = TemporaryDirectory(prefix='samantha-librarian-')
_LIBRARIAN_EPOCH = uuid4().hex


def _librarian_hub(root):
    from app.shared_chat_runtime import make_hub
    return make_hub(root, ephemeral=True)


LIBRARIAN_CHAT = SharedChat(_LIBRARIAN_ROOT.name, hub_factory=_librarian_hub, ephemeral=True)


def shared_chat_service(headers):
    return LIBRARIAN_CHAT if headers.get('X-Samantha-Surface') == 'librarian' else CHAT


def shared_chat_status(token, editor_id, *, service=None):
    if not token:
        return {'ok': True, 'needs_setup': True}
    try:
        return (service or CHAT).status(token, editor_id)
    except ChatError as error:
        return {'ok': False, 'message': str(error)}
    except Exception:
        return {'ok': False, 'message': 'Rozhovor nelze ověřit. Zachovej rozepsaný text a obnov přehled.'}


def shared_chat_action(payload, *, peer='local', service=None):
    try:
        return (service or CHAT).execute(payload, peer=peer)
    except ChatError as error:
        return {'ok': False, 'message': str(error)}
    except Exception:
        return {'ok': False, 'message': 'Výsledek není ověřený. Obnov stav původní zprávy; novou kopii neodesílej.'}


def shared_chat_get(parsed, responder):
    chat_pages = ('/samantha/', '/samantha/librarian/')
    if parsed.path not in (*chat_pages, '/api/samantha-chat/state', '/api/samantha-chat/library/item'):
        return False
    service = shared_chat_service(responder.headers)
    if parsed.path == '/api/samantha-chat/library/item':
        from urllib.parse import parse_qs
        try:
            query = parse_qs(parsed.query, keep_blank_values=True)
            if set(query) - {'id', 'offset', 'sha256'} or any(len(v) != 1 for v in query.values()):
                raise ValueError()
            result = service.library_detail(responder.headers.get('X-Samantha-Client', ''),
                responder.headers.get('X-Samantha-Editor', ''), query.get('id', [''])[0],
                int(query.get('offset', ['0'])[0]), query.get('sha256', [''])[0])
        except Exception:
            result = {'ok': False, 'message': 'Položku nelze ověřit. Obnov výběr v tomto rozhovoru.'}
        responder.respond_json(result, status=HTTPStatus.OK if result['ok'] else HTTPStatus.BAD_REQUEST)
        return True
    if parsed.query:
        responder.respond_json({'ok': False, 'message': 'Neplatný požadavek.'}, status=HTTPStatus.BAD_REQUEST)
    elif parsed.path == '/samantha/librarian/':
        responder.respond_html(SHARED_CHAT_HTML.replace('<body>', f'<body data-librarian-epoch="{_LIBRARIAN_EPOCH}">', 1))
    elif parsed.path in chat_pages:
        responder.respond_html(SHARED_CHAT_HTML)
    else:
        result = shared_chat_status(responder.headers.get('X-Samantha-Client', ''),
                                    responder.headers.get('X-Samantha-Editor', ''), service=service)
        if service is LIBRARIAN_CHAT:
            result['librarian_epoch'] = _LIBRARIAN_EPOCH
        responder.respond_json(result, status=HTTPStatus.OK if result['ok'] else HTTPStatus.BAD_REQUEST)
    return True
