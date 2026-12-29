"""Cockpit routes for the local health archive."""

from base64 import b64decode
from binascii import Error as BinaryError
from http import HTTPStatus
from pathlib import Path
import sqlite3
from urllib.parse import parse_qs, quote

from app.cockpit_personal_connector import _local_client
from app.health_advisor import HealthAdvisor, stock_rows
from app.health_pharmacy import inspect_package, inventory_search, thumbnail
from app.health_records import ARCHIVE_PATH, HealthArchive, MAX_DOCUMENT_BYTES, inspect_file, require_profile


_PAGE = Path(__file__).parent / "frontend" / "cockpit" / "health_records.html"
_ADVISOR_SCRIPT = _PAGE.with_name("health_advisor.js")
_BASE = "/api/health-records/"
ADVISOR = HealthAdvisor()


def _text(payload, key, default=""):
    value = payload.get(key, default)
    if not isinstance(value, str):
        raise ValueError("Neplatný formát údajů zprávy.")
    return value


def _record_id(value):
    if not value.isascii() or not value.isdecimal() or len(value) > 15:
        raise ValueError("Neplatné ID zprávy.")
    return int(value)


def _original(payload):
    encoded = _text(payload, "content")
    if len(encoded) > 4 * ((MAX_DOCUMENT_BYTES + 2) // 3):
        raise ValueError("Soubor může mít nejvýše 6 MiB.")
    try:
        return b64decode(encoded, validate=True)
    except (BinaryError, ValueError) as exc:
        raise ValueError("Soubor se nepodařilo načíst.") from exc


def health_records_route(parsed, handler, *, method="GET"):
    get_routes = {"/health-records/", "/health-records/advisor.js", _BASE + "search",
                  _BASE + "detail", _BASE + "original", _BASE + "advice/status", _BASE + "advice/profile", _BASE + "advice/photo"}
    post_routes = {_BASE + suffix for suffix in ("inspect", "save", "rename", "advice/prepare", "advice/start", "advice/profile",
                                                "advice/inventory", "advice/inspect-package")}
    if parsed.path not in (get_routes if method == "GET" else post_routes):
        return False
    if not _local_client(handler):
        handler.respond_json({"message": "Zdraví je v tomto pilotu dostupné přímo na Macu."},
                             status=HTTPStatus.FORBIDDEN)
        return True
    if parsed.path == "/health-records/":
        handler.respond_html(_PAGE.read_text(encoding="utf-8"))
        return True
    if parsed.path == "/health-records/advisor.js":
        script = _ADVISOR_SCRIPT.read_bytes()
        handler.send_response(HTTPStatus.OK)
        handler.send_header("Content-Type", "application/javascript; charset=utf-8")
        handler.send_header("Cache-Control", "no-store")
        handler.send_header("Content-Length", str(len(script)))
        handler.end_headers()
        handler.wfile.write(script)
        return True
    archive = HealthArchive(ARCHIVE_PATH)
    try:
        if method == "POST":
            payload = handler.read_json()
            profile = require_profile(_text(payload, "profile"))
            if parsed.path == _BASE + "advice/profile":
                handler.respond_json(archive.advisor_profile(profile, changes={
                    key: _text(payload, key) for key in ("birth_date", "person_id", "medication", "risks")}))
                return True
            if parsed.path == _BASE + "advice/inventory":
                handler.respond_json(inventory_search(profile, _text(payload, "query"),
                                                      _text(payload, "expiry", "all"), stock_rows))
                return True
            if parsed.path == _BASE + "advice/inspect-package":
                handler.respond_json(inspect_package(_original(payload)))
                return True
            if parsed.path == _BASE + "advice/prepare":
                handler.respond_json(ADVISOR.prepare(archive, profile, payload))
                return True
            if parsed.path == _BASE + "advice/start":
                if payload.get("report_scope") != "profile":
                    raise ValueError("Načti stránku Zdraví znovu a potvrď použití celého přehledu vybraného profilu.")
                handler.respond_json(ADVISOR.start(
                    profile, _text(payload, "review_id"), payload.get("packages", []),
                    confirmed=payload.get("confirmed"),
                ))
                return True
            if parsed.path == _BASE + "rename":
                renamed = archive.rename(profile, _record_id(_text(payload, "id")), _text(payload, "title"),
                                         _text(payload, "expected_title"))
                if renamed:
                    handler.respond_json({"ok": True})
                else:
                    handler.respond_json({"message": "Zpráva v tomto profilu není dostupná."}, status=HTTPStatus.NOT_FOUND)
                return True
            original = _original(payload)
            if parsed.path == _BASE + "inspect":
                handler.respond_json(inspect_file(original))
            else:
                handler.respond_json(archive.store(
                    profile=profile, original=original, filename=_text(payload, "filename"),
                    title=_text(payload, "title"), exam_date=_text(payload, "exam_date"),
                    transcript=_text(payload, "transcript"),
                ))
            return True
        params = {key: values[0] for key, values in parse_qs(parsed.query).items()}
        profile = require_profile(params.get("profile", ""))
        if parsed.path == _BASE + "advice/profile":
            handler.respond_json(archive.advisor_profile(profile))
            return True
        if parsed.path == _BASE + "advice/photo":
            image = thumbnail(profile, params.get("ref", ""))
            handler.send_response(HTTPStatus.OK)
            handler.send_header("Content-Type", "image/jpeg")
            handler.send_header("Content-Length", str(len(image)))
            handler.send_header("Cache-Control", "private, no-store")
            handler.end_headers()
            handler.wfile.write(image)
            return True
        if parsed.path == _BASE + "advice/status":
            handler.respond_json(ADVISOR.status(profile, params.get("review_id", "")))
            return True
        if parsed.path == _BASE + "search":
            before_id = _record_id(params.get("before", "0"))
            records = archive.search(profile, params.get("q", ""), before_id=before_id)
            handler.respond_json({"records": records[:50],
                                  "next_before": records[49]["id"] if len(records) > 50 else None})
            return True
        record_id = _record_id(params.get("id", ""))
        download = parsed.path == _BASE + "original"
        row = archive.original(profile, record_id) if download else archive.detail(profile, record_id)
        if row is None:
            handler.respond_json({"message": "Zpráva v tomto profilu není dostupná."}, status=HTTPStatus.NOT_FOUND)
        elif download:
            handler.send_response(HTTPStatus.OK)
            handler.send_header("Content-Type", "application/octet-stream")
            handler.send_header("Content-Disposition", "attachment; filename*=UTF-8''" + quote(row["filename"], safe=""))
            handler.send_header("Cache-Control", "no-store")
            handler.send_header("Content-Length", str(len(row["original"])))
            handler.end_headers()
            handler.wfile.write(row["original"])
        else:
            handler.respond_json(row)
    except ValueError as exc:
        handler.respond_json({"message": str(exc)}, status=HTTPStatus.BAD_REQUEST)
    except (OSError, sqlite3.Error):
        handler.respond_json({"message": "Zdravotní archiv není dostupný."}, status=HTTPStatus.SERVICE_UNAVAILABLE)
    return True
