"""Local WhatsApp group identities and author labels. No messaging operations."""
from contextlib import contextmanager, closing
from pathlib import Path
import re
import sqlite3
import unicodedata

from app.personal_connector import ConnectorError
from app.personal_connector_whatsapp import PHONE, fingerprint

STORE = "Library/Group Containers/group.net.whatsapp.WhatsApp.shared/ChatStorage.sqlite"
GROUP = re.compile(r"[0-9]{1,24}(?:-[0-9]{1,24})?@g\.us")
UNKNOWN = "Neznámý člen"


def scope_error():
    raise ConnectorError("SEARCH_SCOPE_UNVERIFIED", "Nelze jednoznačně ověřit povolenou konverzaci.")


@contextmanager
def readonly(path):
    if not path.is_file() or any(Path(str(path) + s).is_symlink() for s in ("", "-wal", "-shm")):
        raise OSError()
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=1)) as db:
        db.execute("PRAGMA query_only=ON")
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA temp_store=MEMORY")
        db.execute("BEGIN")
        yield db


def _label(value):
    if (not isinstance(value, str) or not value.strip() or len(value) > 100 or "@" in value
            or any(unicodedata.category(c).startswith("C") for c in value)
            or not any(c.isalpha() for c in value) or sum(c.isdigit() for c in value) >= 7):
        return None
    return value.strip()


def member_labels(members, aliases):
    """Resolve only members of the selected group(s). Never return raw phone numbers or JIDs."""
    labels = {}
    pending = {}
    for key, jid, full, first in members:
        if not isinstance(jid, str):
            continue
        if jid.endswith("@s.whatsapp.net"):
            phone = "+" + jid.removesuffix("@s.whatsapp.net")
            if not PHONE.fullmatch(phone):
                continue
            if phone in aliases:
                labels[key] = aliases[phone]
                continue
            lookup = ("ZPHONENUMBER", phone)
        elif re.fullmatch(r"[0-9]+@lid", jid):
            lookup = ("ZLID", jid)
        else:
            continue
        labels[key] = _label(full) or _label(first)
        pending.setdefault(lookup, []).append(key)
    if pending:
        try:
            with readonly((Path.home() / STORE).with_name("ContactsV2.sqlite")) as contacts:
                for (field, value), keys in pending.items():
                    # Column names are chosen above, never supplied by a caller.
                    rows = contacts.execute(f"""SELECT ZPHONENUMBER, ZFULLNAME, ZGIVENNAME
                        FROM ZWAADDRESSBOOKCONTACT WHERE {field}=? LIMIT 2""", (value,)).fetchall()
                    if len(rows) == 1:
                        phone, full, first = rows[0]
                        label = aliases.get(phone) or _label(full) or _label(first)
                        if label:
                            for key in keys:
                                labels[key] = label
        except (OSError, sqlite3.Error):
            # A missing address book must not invent a sender or expose its identifier.
            pass
    return labels


def verify_group(db, jid):
    if not isinstance(jid, str) or not GROUP.fullmatch(jid):
        scope_error()
    rows = db.execute("""SELECT c.Z_PK,c.ZGROUPINFO,c.ZSESSIONTYPE,c.ZREMOVED,c.ZHIDDEN,g.ZSTATE
        FROM ZWACHATSESSION c LEFT JOIN ZWAGROUPINFO g ON g.Z_PK=c.ZGROUPINFO AND g.ZCHATSESSION=c.Z_PK
        WHERE c.ZCONTACTJID=? LIMIT 2""", (jid,)).fetchall()
    if len(rows) != 1 or rows[0][2:] != (1, 0, 0, 0) or not all(type(v) is int for v in rows[0][:2]):
        scope_error()
    return {"chat": rows[0][0], "group_info": rows[0][1], "jid": jid}


def group_members(db, chat, *, active=False):
    return db.execute("""SELECT Z_PK,ZMEMBERJID,ZCONTACTNAME,ZFIRSTNAME FROM ZWAGROUPMEMBER
        WHERE ZCHATSESSION=? AND (?=0 OR ZISACTIVE=1) ORDER BY Z_PK""", (chat, int(active))).fetchall()


def candidates(db, store):
    rows = db.execute("""SELECT c.Z_PK,c.ZCONTACTJID,c.ZPARTNERNAME FROM ZWACHATSESSION c
        JOIN ZWAGROUPINFO g ON g.Z_PK=c.ZGROUPINFO AND g.ZCHATSESSION=c.Z_PK
        WHERE c.ZSESSIONTYPE=1 AND c.ZREMOVED=0 AND c.ZHIDDEN=0 AND g.ZSTATE=0
        ORDER BY c.ZPARTNERNAME,c.Z_PK""")
    for chat, jid, title in rows:
        if not isinstance(jid, str) or not GROUP.fullmatch(jid):
            continue
        members = group_members(db, chat, active=True)
        if not members:
            continue
        token = fingerprint([store, chat, jid, title, [(key, address) for key, address, *_ in members]])
        yield token, jid, title, members
