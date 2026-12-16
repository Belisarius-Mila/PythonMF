"""Read-only text search in the local Mac history of explicitly permitted chats."""
from contextlib import contextmanager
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
from app.personal_connector_groups import (
    STORE, UNKNOWN, candidates, group_members, member_labels, readonly, scope_error as _scope_error, verify_group,
)

PRAGUE = ZoneInfo("Europe/Prague")
APPLE_EPOCH = 978307200


def _invalid():
    raise ConnectorError("INVALID_ARGUMENTS", "Zadej jeden chat nebo všechny povolené chaty, 1 až 8 výrazů a případně období ve tvaru RRRR-MM-DD.")


def _day(value, *, after=False):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        _invalid()
    try:
        day = date.fromisoformat(value) + timedelta(days=int(after))
        return datetime.combine(day, time.min, PRAGUE).timestamp() - APPLE_EPOCH
    except (ValueError, OverflowError):
        _invalid()


def _fold(text):
    if text.isascii():
        return text.casefold()
    return "".join(ch for ch in unicodedata.normalize("NFD", text.casefold())
                   if not unicodedata.combining(ch))


def _query(keywords, from_date, to_date, limit, *, allow_empty=False):
    if not isinstance(keywords, list) or not (0 if allow_empty else 1) <= len(keywords) <= 8 or type(limit) is not int or not 1 <= limit <= 20:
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


def _direct(db, phone):
    if not isinstance(phone, str) or not PHONE.fullmatch(phone):
        _scope_error()
    chats = db.execute("""
        SELECT Z_PK, ZSESSIONTYPE, ZREMOVED, ZHIDDEN, ZGROUPINFO
        FROM ZWACHATSESSION WHERE ZCONTACTJID=? LIMIT 2
    """, (phone[1:] + "@s.whatsapp.net",)).fetchall()
    if len(chats) != 1 or chats[0][1:] != (0, 0, 0, None) or type(chats[0][0]) is not int:
        _scope_error()
    return chats[0][0]


@contextmanager
def _history(phone=None):
    """Use one consistent read transaction, including committed WAL pages. No user paths."""
    try:
        with readonly(Path.home() / STORE) as db:
            deadline = clock.monotonic() + 4
            db.set_progress_handler(lambda: int(clock.monotonic() > deadline), 5000)
            stores = db.execute("SELECT Z_UUID FROM Z_METADATA LIMIT 2").fetchall()
            if len(stores) != 1 or not isinstance(stores[0][0], str) or not stores[0][0]:
                _scope_error()
            identity = {"store": stores[0][0]}
            if phone is not None:
                identity["chat"] = _direct(db, phone)
            yield db, identity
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


def _groups(grants):
    return {key: grant for key, grant in grants.items() if grant.get("kind") == "group"}


def _has_contacts(con):
    return con.execute("SELECT 1 FROM sqlite_master WHERE name='wa_contacts'").fetchone() is not None


def _alias(value):
    if not isinstance(value, str) or any(unicodedata.category(c).startswith("C") for c in value):
        _invalid()
    return name(value)


def group_options(connector):
    """Only invoked by a human on loopback. Never enumerate chats from MCP."""
    if not connector.status()["enabled"]:
        _scope_error()
    with _history() as (db, identity):
        options = []
        for token, _, title, members in candidates(db, identity["store"]):
            title = (title or "").strip()
            labels = member_labels(members[:5], {})
            preview = ", ".join(label for label in labels.values() if label)
            options.append({"selection": token, "title": title, "members": len(members), "preview": preview})
    return {"groups": options}


def _enable_group(con, grants, payload):
    alias = _alias(payload["alias"])
    key = alias.casefold()
    if (key == "demo-whatsapp" or any(g["alias"].casefold() == key for g in _groups(grants).values())
            or (_has_contacts(con) and con.execute(
                "SELECT 1 FROM wa_contacts WHERE active=1 AND alias_key=?", (key,)).fetchone())):
        raise ConnectorError("INVALID_ARGUMENTS", "Zvol jiný název. Každý chat musí mít vlastní alias.")
    selection = check_id(payload["selection"])
    with _history() as (db, identity):
        found = [jid for token, jid, *_ in candidates(db, identity["store"]) if token == selection]
        if len(found) != 1 or any(g["jid"] == found[0] for g in _groups(grants).values()):
            _scope_error()
        group = verify_group(db, found[0])
    gid = secrets.token_urlsafe(24)
    grants[gid] = {**identity, **group, "kind": "group", "alias": alias, "nonce": secrets.token_hex(16)}
    return gid


def control_search(connector, payload):
    """Local human control only. Never callable from an MCP/worker job."""
    fields = {"enable_search": {"contact_id"}, "disable_search": {"contact_id"},
              "enable_group_search": {"selection", "alias"}, "disable_group_search": {"group_id"},
              "enable_media_search": {"grant_id"}, "disable_media_search": {"grant_id"}}
    action = payload.get("action") if isinstance(payload, dict) else None
    if (not isinstance(action, str) or action not in fields or set(payload) != fields[action] | {"action", "confirmed"}
            or payload["confirmed"] is not True):
        raise ConnectorError("CONFIRMATION_REQUIRED", "Přístup k chatu povol na tomto Macu.")
    if not connector.database.exists():
        _scope_error()
    with connector._db(write=True) as con:
        config = connector._config(con)
        grants = config.setdefault("wa_search", {})
        if action in ("enable_media_search", "disable_media_search"):
            cid = check_id(payload["grant_id"])
            if not config["enabled"] or cid not in grants:
                _scope_error()
            if action == "enable_media_search":
                grants[cid].setdefault("media_nonce", secrets.token_hex(32))
            else:
                grants[cid].pop("media_nonce", None)
        elif action.startswith("disable_"):
            group = action == "disable_group_search"
            cid = check_id(payload["group_id" if group else "contact_id"])
            if cid in grants and (cid in _groups(grants)) != group:
                _scope_error()
            grants.pop(cid, None)
            if group:
                config.get('wa_send', {}).get('recipients', {}).pop(cid, None)
        elif not config["enabled"]:
            _scope_error()
        elif action == "enable_group_search":
            cid = _enable_group(con, grants, payload)
        else:
            cid = check_id(payload["contact_id"])
            if not _has_contacts(con):
                _scope_error()
            row = con.execute("SELECT * FROM wa_contacts WHERE active=1 AND id=?", (cid,)).fetchone()
            if (not row or row["alias_key"] == "demo-whatsapp" or _contact(con, row["alias_key"])["id"] != cid
                    or any(g["alias"].casefold() == row["alias_key"] for g in _groups(grants).values())):
                _scope_error()
            with _history(json.loads(row["body"])["phone"]) as (_, identity):
                grants[cid] = {**identity, "revision": row["revision"], "nonce": secrets.token_hex(16)}
        con.execute("UPDATE config SET body=? WHERE singleton=1", (json.dumps(config),))
    if action in ("enable_media_search", "disable_media_search"):
        return {"media_enabled": bool(grants[cid].get("media_nonce"))}
    return {"search_enabled": cid in grants}


def _permissions(connector, alias):
    """Resolve the exact requested set twice, including nonces to detect revoke/regrant."""
    if not connector.database.exists():
        raise ConnectorError("SEARCH_DISABLED", "Vyhledávání není povolené.")
    with connector._db() as con:
        con.execute("BEGIN")
        config = connector._config(con)
        grants = config.get("wa_search", {}) if config["enabled"] else {}
        contacts = {}
        if grants and _has_contacts(con):
            for row in con.execute("SELECT * FROM wa_contacts WHERE active=1"):
                contacts.setdefault(row["alias_key"], []).append(row)
        allowed, aliases = {}, {}
        for cid, grant in _groups(grants).items():
            key = grant["alias"].casefold()
            if alias is None or alias == key:
                if key in contacts or key in allowed:
                    _scope_error()
                allowed[key] = (grant["alias"], None, grant)
        for key, rows in contacts.items():
            for row in rows:
                grant = grants.get(row["id"])
                if not grant:
                    continue
                if len(rows) != 1 or grant.get("revision") != row["revision"]:
                    if alias is None or alias == key:
                        _scope_error()
                    continue
                body = json.loads(row["body"])
                phone = body["phone"]
                if not isinstance(phone, str) or not PHONE.fullmatch(phone):
                    _scope_error()
                aliases[phone] = body["alias"] if phone not in aliases else None
                if alias is None or alias == key:
                    allowed[key] = (body["alias"], phone, grant)
        if allowed:
            if alias is None and len(allowed) != len(grants):
                _scope_error()
            return allowed, {p: a for p, a in aliases.items() if a}
    raise ConnectorError("SEARCH_DISABLED", "Na Macu jednou povol vyhledávání pro tento chat.")


def _text_rows(db, chat, group, start, end, *, metadata_only=False):
    fields = 'ZMESSAGEDATE' if metadata_only else 'ZMESSAGEDATE, ZISFROMME, ZTEXT, ZGROUPMEMBER'
    return db.execute(f"""
        SELECT {fields} FROM ZWAMESSAGE
        WHERE ZCHATSESSION=? AND ZMESSAGETYPE=0 AND (?=1 OR ZGROUPMEMBER IS NULL)
          AND ZMESSAGEDATE>=? AND ZMESSAGEDATE<? AND ZISFROMME IN (0,1)
          AND ZMESSAGEERRORSTATUS=0 AND ZMESSAGESTATUS>0 AND ZTEXT IS NOT NULL
        ORDER BY ZMESSAGEDATE DESC, Z_PK DESC
    """, (chat, int(group), start, end))


def _read(db, chat, alias, query, limit, members, author, archive, operator, window):
    from app.personal_connector_unified import LIMITATION, in_time, text_stream
    start, end, patterns = query
    matches, total, checked, unknown = [], 0, 0, 0
    group = members is not None
    rows = _text_rows(db, chat, group, start, end)
    for stamp, mine, text, sender, source in text_stream(rows, archive, alias, members):
        if not in_time(stamp,window):
            continue
        checked += 1
        if not sender:
            unknown += 1
        if author is not None:
            if _fold(author) == "ja":
                if not mine:
                    continue
            elif mine or not sender or _fold(sender) != _fold(author):
                continue
        folded = _fold(text)
        hits = [(term, match.start()) for term, rx in patterns if (match := rx.search(folded))]
        if not hits or operator=="AND" and len(hits)!=len(patterns):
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
        matches.append((stamp, {"sent_at": datetime.fromtimestamp(stamp + APPLE_EPOCH, PRAGUE).isoformat(timespec="seconds"),
                                "chat_alias": alias, "chat_type": "group" if group else "direct",
                                "sender": sender or UNKNOWN, "from_me": bool(mine) if mine is not None else None,
                                "source":source,"available_locally":True,"coverage_limit":LIMITATION,
                                "snippet": snippet, "matched_terms": [term for term, _ in hits]}))
    return matches, total, checked, unknown


def _verified_chats(db, identity, allowed):
    verified = {}
    for alias, phone, grant in allowed.values():
        if phone is None:
            target = verify_group(db, grant["jid"])
        else:
            target = {"chat": _direct(db, phone)}
        if target["chat"] in verified or any(grant.get(k) != v for k, v in {**identity, **target}.items()):
            _scope_error()
        verified[target["chat"]] = (alias, phone is None)
    return verified


def search_whatsapp(connector, contact_alias=None, keywords=None, from_date=None, to_date=None, limit=20,
                    *, all_allowed=False, author=None, operator="OR", from_time=None, to_time=None):
    from app.personal_connector_archive import fetch
    from app.personal_connector_unified import LIMITATION,filters
    window=filters(operator,from_time,to_time)
    if type(all_allowed) is not bool or all_allowed != (contact_alias is None):
        _invalid()
    key = None if all_allowed else _alias(contact_alias).casefold()
    author = _alias(author).casefold() if author is not None else None
    query = _query(keywords, from_date, to_date, limit)
    allowed, aliases = _permissions(connector, key)
    matches, total, checked, unknown = [], 0, 0, 0
    imported=0
    with _history() as (db, identity):
        verified = _verified_chats(db, identity, allowed)
        for chat, (alias, group) in verified.items():
            members = member_labels(group_members(db, chat), aliases) if group else None
            archive=fetch(connector,allowed[alias.casefold()][2],False,*query[:2])
            imported+=len(archive)
            rows, count, scanned, missing = _read(db, chat, alias, query, limit, members, author,archive,operator,window)
            matches.extend(rows)
            total += count
            checked += scanned
            unknown += missing
    if _permissions(connector, key) != (allowed, aliases):
        _scope_error()
    # Numeric timestamps also order the repeated hour at the end of daylight saving time.
    matches.sort(key=lambda hit: hit[0], reverse=True)
    scope = {"all_allowed": True} if all_allowed else {"contact_alias": allowed[key][0]}
    return {"state": "done", "mode": "live", **scope, "chats_checked": len(allowed),
            "coverage": "local_text_and_archive" if imported else "local_text_only",
            "coverage_limit": LIMITATION, "complete_history":False, "checked": checked, "unknown_senders": unknown,
            "total_matches": total, "has_more": total > limit,
            "matches": [item for _, item in reversed(matches[:limit])]}
