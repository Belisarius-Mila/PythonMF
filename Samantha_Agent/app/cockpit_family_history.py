"""Serve only catalogued, self-contained albums from ~/Cockpit/Genealogie."""

from contextlib import ExitStack, contextmanager
import html
import json
import os
import re
import stat
import sys
from http import HTTPStatus
from pathlib import Path


_ASSETS = Path(__file__).parent / "frontend" / "cockpit"
_CATALOG = Path.home() / "Library/Application Support/SamanthaFamilyHistory/branches.json"
_COCKPIT_ROOT = Path.home() / "Cockpit"
_DATALESS = getattr(stat, "SF_DATALESS", 0x40000000) if sys.platform == "darwin" else 0
_BASE = "/family-history/"
# The album contains scripts and data images. Give it an opaque origin, with
# no access to the parent Cockpit, while permitting links to archive scans.
_ALBUM_POLICY = (
    "sandbox allow-scripts allow-popups allow-popups-to-escape-sandbox; "
    "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
    "img-src data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
)


def _branches():
    try:
        rows = json.loads(_CATALOG.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if not isinstance(rows, list) or len(rows) != 4:
        return []
    branches = []
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("title"), str) or not row["title"].strip():
            return []
        name = row.get("file")
        valid = isinstance(name, str) and re.fullmatch(r"Rodokmen[\w -]+\.html", name)
        branches.append((html.escape(row["title"]), name if valid else None, bool(name)))
    return branches


@contextmanager
def _album(name):
    # Pin both directories. A Finder alias or symlink must never redirect the server.
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    with ExitStack() as stack:
        root = os.open(_COCKPIT_ROOT, flags)
        stack.callback(os.close, root)
        folder = os.open("Genealogie", flags, dir_fd=root)
        stack.callback(os.close, folder)
        info = os.stat(name, dir_fd=folder, follow_symlinks=False)
        if not stat.S_ISREG(info.st_mode) or getattr(info, "st_flags", 0) & _DATALESS:
            raise FileNotFoundError
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=folder)
        with os.fdopen(fd, "rb") as stream:
            if not os.path.samestat(info, os.fstat(fd)):
                raise FileNotFoundError
            yield stream, info


def _available(name):
    try:
        with _album(name):
            return True
    except OSError:
        return False


def _read_album(name):
    # A placeholder can advertise the full size even when the first read fails.
    # Finish the read before committing HTTP 200 and Content-Length.
    with _album(name) as (stream, info):
        body = stream.read()
        after = os.fstat(stream.fileno())
        if (not body or len(body) != info.st_size or after.st_size != info.st_size
                or after.st_mtime_ns != info.st_mtime_ns):
            raise OSError("Incomplete album")
        return body


def _send(handler, source, mime, *, status=HTTPStatus.OK, policy=None):
    handler.send_response(status)
    handler.send_header("Content-Type", mime)
    handler.send_header("Cache-Control", "private, no-store")
    handler.send_header("Referrer-Policy", "no-referrer")
    handler.send_header("X-Content-Type-Options", "nosniff")
    handler.send_header("Cross-Origin-Resource-Policy", "same-origin")
    if policy:
        handler.send_header("Content-Security-Policy", policy)
    handler.send_header("Content-Length", str(len(source)))
    handler.end_headers()
    handler.wfile.write(source)


def _page(handler, text, status=HTTPStatus.OK):
    page = (_ASSETS / "family_history.html").read_text(encoding="utf-8")
    _send(handler, page.replace("{{BRANCHES}}", text).encode(), "text/html; charset=utf-8",
          status=status, policy="default-src 'none'; style-src 'unsafe-inline'; img-src 'self'; "
                                "base-uri 'none'; form-action 'none'; frame-ancestors 'none'")


def family_history_route(parsed, handler):
    if not parsed.path.startswith(_BASE):
        return False

    if parsed.path == _BASE + "harvest.webp":
        _send(handler, (_ASSETS / "harvest.webp").read_bytes(), "image/webp")
        return True

    branches = _branches()
    if parsed.path == _BASE and branches:
        buttons = []
        for number, (title, name, configured) in enumerate(branches, 1):
            if name and _available(name):
                buttons.append(f'<a href="{_BASE}{number}" target="_blank" rel="noopener noreferrer">'
                               f'{title}<small>Otevřít rodokmen ↗</small></a>')
            else:
                state = "Soubor není dostupný" if configured else "Připravujeme"
                buttons.append(f'<button type="button" disabled>{title}<small>{state}</small></button>')
        _page(handler, "\n".join(buttons))
        return True

    match = re.fullmatch(r"/family-history/([1-4])", parsed.path)
    if match and branches:
        name = branches[int(match[1]) - 1][1]
        if name:
            try:
                body = _read_album(name)
            except (FileNotFoundError, NotADirectoryError):
                pass
            except OSError:
                _page(handler, '<p class="message">Rodokmen se nepodařilo načíst. '
                               '<a href="/family-history/">Zpět na výběr rodů</a></p>',
                      HTTPStatus.SERVICE_UNAVAILABLE)
                return True
            else:
                _send(handler, body, "text/html; charset=utf-8", policy=_ALBUM_POLICY)
                return True

    _page(handler, '<p class="message">Rodokmen není dostupný. '
                   '<a href="/family-history/">Zpět na výběr rodů</a></p>', HTTPStatus.NOT_FOUND)
    return True
