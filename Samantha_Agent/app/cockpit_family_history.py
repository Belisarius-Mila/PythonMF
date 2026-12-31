"""Private family albums. Only locally selected Documents files are served."""

import html
import json
import os
import re
import shutil
import stat
from http import HTTPStatus
from pathlib import Path


_ASSETS = Path(__file__).parent / "frontend" / "cockpit"
_CATALOG = Path.home() / "Library/Application Support/SamanthaFamilyHistory/branches.json"
_DOCUMENTS = Path.home() / "Documents"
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
        path = None
        if isinstance(name, str) and re.fullmatch(r"Rodokmen[\w -]+\.html", name):
            candidate = _DOCUMENTS / name
            try:
                if stat.S_ISREG(candidate.lstat().st_mode):
                    path = candidate
            except OSError:
                pass
        branches.append((html.escape(row["title"]), path, bool(name)))
    return branches


def _send(handler, source, mime, *, status=HTTPStatus.OK, policy=None):
    handler.send_response(status)
    handler.send_header("Content-Type", mime)
    handler.send_header("Cache-Control", "private, no-store")
    handler.send_header("Referrer-Policy", "no-referrer")
    handler.send_header("X-Content-Type-Options", "nosniff")
    handler.send_header("Cross-Origin-Resource-Policy", "same-origin")
    if policy:
        handler.send_header("Content-Security-Policy", policy)
    size = len(source) if isinstance(source, bytes) else os.fstat(source.fileno()).st_size
    handler.send_header("Content-Length", str(size))
    handler.end_headers()
    if isinstance(source, bytes):
        handler.wfile.write(source)
    else:
        shutil.copyfileobj(source, handler.wfile, length=256 * 1024)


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
        for number, (title, path, configured) in enumerate(branches, 1):
            if path:
                buttons.append(f'<a href="{_BASE}{number}" target="_blank" rel="noopener noreferrer">'
                               f'{title}<small>Otevřít rodokmen ↗</small></a>')
            else:
                state = "Soubor není dostupný" if configured else "Připravujeme"
                buttons.append(f'<button type="button" disabled>{title}<small>{state}</small></button>')
        _page(handler, "\n".join(buttons))
        return True

    match = re.fullmatch(r"/family-history/([1-4])", parsed.path)
    if match and branches:
        path = branches[int(match[1]) - 1][1]
        if path:
            try:
                album = open(path, "rb", opener=lambda name, flags: os.open(name, flags | os.O_NOFOLLOW))
            except OSError:
                pass
            else:
                with album:
                    _send(handler, album, "text/html; charset=utf-8", policy=_ALBUM_POLICY)
                return True

    _page(handler, '<p class="message">Rodokmen není dostupný. '
                   '<a href="/family-history/">Zpět na výběr rodů</a></p>', HTTPStatus.NOT_FOUND)
    return True
