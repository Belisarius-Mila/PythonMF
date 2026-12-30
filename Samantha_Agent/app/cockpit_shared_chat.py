"""Knihovník HTTP adapter under Cockpit's existing host/origin checks."""
from http import HTTPStatus
from tempfile import TemporaryDirectory
from uuid import uuid4

from app.shared_chat import LibrarianChat, ChatError
from app.cockpit_frontend import LIBRARIAN_HTML

_LIBRARIAN_ROOT = TemporaryDirectory(prefix='samantha-librarian-')
_LIBRARIAN_EPOCH = uuid4().hex


LIBRARIAN_CHAT = LibrarianChat(_LIBRARIAN_ROOT.name)


def librarian_status(token, editor_id):
    if not token:
        return {'ok': True, 'needs_setup': True}
    try:
        return LIBRARIAN_CHAT.status(token, editor_id)
    except ChatError as error:
        return {'ok': False, 'message': str(error)}
    except Exception:
        return {'ok': False, 'message': 'Rozhovor nelze ověřit. Zachovej rozepsaný text a obnov přehled.'}


def librarian_action(payload):
    try:
        return LIBRARIAN_CHAT.execute(payload)
    except ChatError as error:
        return {'ok': False, 'message': str(error)}
    except Exception:
        return {'ok': False, 'message': 'Výsledek není ověřený. Obnov stav původní zprávy; novou kopii neodesílej.'}


def librarian_get(parsed, responder):
    if parsed.path not in ('/samantha/librarian/', '/api/librarian/state', '/api/librarian/library/item'):
        return False
    if parsed.path == '/api/librarian/library/item':
        from urllib.parse import parse_qs
        try:
            query = parse_qs(parsed.query, keep_blank_values=True)
            if set(query) - {'id', 'offset', 'sha256'} or any(len(v) != 1 for v in query.values()):
                raise ValueError()
            result = LIBRARIAN_CHAT.library_detail(responder.headers.get('X-Samantha-Client', ''),
                responder.headers.get('X-Samantha-Editor', ''), query.get('id', [''])[0],
                int(query.get('offset', ['0'])[0]), query.get('sha256', [''])[0])
        except Exception:
            result = {'ok': False, 'message': 'Položku nelze ověřit. Obnov výběr v tomto rozhovoru.'}
        responder.respond_json(result, status=HTTPStatus.OK if result['ok'] else HTTPStatus.BAD_REQUEST)
        return True
    if parsed.query:
        responder.respond_json({'ok': False, 'message': 'Neplatný požadavek.'}, status=HTTPStatus.BAD_REQUEST)
    elif parsed.path == '/samantha/librarian/':
        body = f'<body class="librarian-view" data-librarian-epoch="{_LIBRARIAN_EPOCH}">'
        responder.respond_html(LIBRARIAN_HTML.replace('<body>', body, 1))
    else:
        result = librarian_status(responder.headers.get('X-Samantha-Client', ''),
                                  responder.headers.get('X-Samantha-Editor', ''))
        result['librarian_epoch'] = _LIBRARIAN_EPOCH
        responder.respond_json(result, status=HTTPStatus.OK if result['ok'] else HTTPStatus.BAD_REQUEST)
    return True
