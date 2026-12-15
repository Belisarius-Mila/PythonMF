"""Read-only text search in the local Mac history of a single allowed direct chat."""
from contextlib import closing, contextmanager
from datetime import date, datetime, time, timedelta
from pathlib import Path
import json
import re
import secrets
import sqlite3
import time as clock
import unicodedata
from zoneinfo import ZoneInfo

from app.personal_connector import ConnectorError
from app.personal_connector_whatsapp import PHONE, check_id, name

PRAGUE = ZoneInfo("Europe/Prague")
APPLE_EPOCH = 978307200
STORE = "Library/Group Containers/group.net.whatsapp.WhatsApp.shared/ChatStorage.sqlite"


def _invalid():
    raise ConnectorError("INVALID_ARGUMENTS", "Zadej kontakt, 1 až 8 výrazů a případně období ve tvaru RRRR-MM-DD.")


def _day(value, *, after=False):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        _invalid()
    try:
        day = date.fromisoformat(value) + timedelta(days=int(after))
        return datetime.combine(day, time.min, PRAGUE).timestamp() - APPLE_EPOCH
    except (ValueError, OverflowError):
        _invalid()


def _fold(text):
    return "".join(ch for ch in unicodedata.normalize("NFD", text.casefold())
                   if not unicodedata.combining(ch))


def _query(keywords, from_date, to_date, limit):
    if not isinstance(keywords, list) or not 1 <= len(keywords) <= 8 or type(limit) is not int or not 1 <= limit <= 20:
        _invalid()
    start = _day(from_date) if from_date is not None else 0
    end = _day(to_date, after=True) if to_date is not None else 253402300799 - APPLE_EPOCH
    if start >= end:
        _invalid()
    patterns = {}
    for raw in keywords:
        if not isinstance(raw, str) or len(raw) > 64 or any(unicodedata.category(c).startswith("C") for c in raw):
            _invalid()
        term = raw.strip()
        key = _fold(term)
        if sum(ch.isalnum() for ch in key) < 2:
            _invalid()
        # Avoid e.g. AST in "vlastní". Longer words also match Czech inflection.
        pattern = r"\s+".join(re.escape(part) for part in key.split())
        if len(key) <= 3:
            pattern = r"(?<!\w)" + pattern + r"(?!\w)"
        patterns.setdefault(key, (term, re.compile(pattern)))
    return start, end, list(patterns.values())


def _scope_error():
    raise ConnectorError("SEARCH_SCOPE_UNVERIFIED", "Nelze jednoznačně ověřit povolenou přímou konverzaci.")


@contextmanager
def _history(phone):
    """Use one consistent read transaction, including committed WAL pages. No user paths."""
    if not PHONE.fullmatch(phone):
        _scope_error()
    path = Path.home() / STORE
    try:
        if not path.is_file() or path.is_symlink() or any(Path(str(path) + s).is_symlink() for s in ("-wal", "-shm")):
            raise OSError()
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=1)) as db:
            db.execute("PRAGMA query_only=ON")
            db.execute("PRAGMA trusted_schema=OFF")
            db.execute("PRAGMA temp_store=MEMORY")
            deadline = clock.monotonic() + 4
            db.set_progress_handler(lambda: int(clock.monotonic() > deadline), 5000)
            db.execute("BEGIN")
            stores = db.execute("SELECT Z_UUID FROM Z_METADATA LIMIT 2").fetchall()
            chats = db.execute("""
                SELECT Z_PK, ZSESSIONTYPE, ZREMOVED, ZHIDDEN, ZGROUPINFO
                FROM ZWACHATSESSION WHERE ZCONTACTJID=? LIMIT 2
            """, (phone[1:] + "@s.whatsapp.net",)).fetchall()
            if (len(stores) != 1 or not isinstance(stores[0][0], str) or not stores[0][0]
                    or len(chats) != 1 or chats[0][1:] != (0, 0, 0, None)):
                _scope_error()
            yield db, {"store": stores[0][0], "chat": chats[0][0]}
    except ConnectorError:
        raise
    except (OSError, sqlite3.Error, OverflowError, ValueError, TypeError):
        raise ConnectorError("HISTORY_UNAVAILABLE", "Místní historie WhatsAppu není dostupná v podporovaném formátu.") from None


def _contact(con, alias):
    rows = con.execute("SELECT * FROM wa_contacts WHERE active=1 AND alias_key=? LIMIT 2",
                       (name(alias).casefold(),)).fetchall()
    if len(rows) != 1:
        _scope_error()
    return rows[0]


def control_search(connector, payload):
    """Local human control only. Never callable from an MCP/worker job."""
    if (not isinstance(payload, dict) or set(payload) != {"action", "contact_id", "confirmed"}
            or payload["confirmed"] is not True or payload["action"] not in ("enable_search", "disable_search")):
        raise ConnectorError("CONFIRMATION_REQUIRED", "Přístup k chatu povol na tomto Macu.")
    cid = check_id(payload["contact_id"])
    if not connector.database.exists():
        _scope_error()
    with connector._db(write=True) as con:
        config = connector._config(con)
        grants = config.setdefault("wa_search", {})
        if payload["action"] == "disable_search":
            grants.pop(cid, None)
        else:
            if not config["enabled"] or not con.execute("SELECT 1 FROM sqlite_master WHERE name='wa_contacts'").fetchone():
                _scope_error()
            row = con.execute("SELECT * FROM wa_contacts WHERE active=1 AND id=?", (cid,)).fetchone()
            if not row or row["alias_key"] == "demo-whatsapp" or _contact(con, row["alias_key"])["id"] != cid:
                _scope_error()
            with _history(json.loads(row["body"])["phone"]) as (_, identity):
                grants[cid] = {**identity, "revision": row["revision"], "nonce": secrets.token_hex(16)}
        con.execute("UPDATE config SET body=? WHERE singleton=1", (json.dumps(config),))
    return {"search_enabled": cid in grants}


def _permission(connector, alias):
    if not connector.database.exists():
        raise ConnectorError("SEARCH_DISABLED", "Vyhledávání není povolené.")
    with connector._db() as con:
        con.execute("BEGIN")
        config = connector._config(con)
        if config["enabled"] and config.get("wa_search"):
            row = _contact(con, alias)
            grant = config["wa_search"].get(row["id"])
            if grant and grant["revision"] == row["revision"]:
                return json.loads(row["body"]), grant
    raise ConnectorError("SEARCH_DISABLED", "Na Macu jednou povol vyhledávání pro tento kontakt.")


def _read(db, chat, alias, query, limit):
    start, end, patterns = query
    matches, total, checked = [], 0, 0
    rows = db.execute("""
        SELECT ZMESSAGEDATE, ZISFROMME, ZTEXT FROM ZWAMESSAGE
        WHERE ZCHATSESSION=? AND ZMESSAGETYPE=0 AND ZGROUPMEMBER IS NULL
          AND ZMESSAGEDATE>=? AND ZMESSAGEDATE<? AND ZISFROMME IN (0,1)
          AND ZMESSAGEERRORSTATUS=0 AND ZMESSAGESTATUS>0 AND ZTEXT IS NOT NULL
        ORDER BY ZMESSAGEDATE DESC, Z_PK DESC
    """, (chat, start, end))
    for stamp, mine, text in rows:
        checked += 1
        if not isinstance(text, str) or not isinstance(stamp, (float, int)):
            _scope_error()
        folded = _fold(text)
        hits = [(term, match.start()) for term, rx in patterns if (match := rx.search(folded))]
        if not hits:
            continue
        total += 1
        if len(matches) >= limit:
            continue
        # Map folded offsets back to the original string only for long snippets.
        left = 0
        if len(text) > 420:
            target = min(pos for _, pos in hits)
            pos = 0
            for index, ch in enumerate(text):
                pos += len(_fold(ch))
                if pos > target:
                    left = max(0, min(index - 140, len(text) - 420))
                    break
        snippet = ("…" if left else "") + text[left:left + 420] + ("…" if left + 420 < len(text) else "")
        matches.append({"sent_at": datetime.fromtimestamp(stamp + APPLE_EPOCH, PRAGUE).isoformat(timespec="seconds"),
                        "sender": "Já" if mine else alias, "from_me": bool(mine),
                        "snippet": snippet, "matched_terms": [term for term, _ in hits]})
    return {"state": "done", "mode": "live", "contact_alias": alias,
            "coverage": "local_text_only", "checked": checked, "total_matches": total,
            "has_more": total > len(matches), "matches": matches[::-1]}


def search_whatsapp(connector, contact_alias, keywords, from_date=None, to_date=None, limit=20):
    query = _query(keywords, from_date, to_date, limit)
    contact, grant = _permission(connector, contact_alias)
    with _history(contact["phone"]) as (db, identity):
        if any(grant[key] != value for key, value in identity.items()):
            _scope_error()
        result = _read(db, identity["chat"], contact["alias"], query, limit)
    if _permission(connector, contact_alias) != (contact, grant):
        _scope_error()
    return result
