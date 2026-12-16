"""Private reply notes. No provider, send operation, model, or calendar writes."""
import base64
import json
import secrets
from datetime import datetime
from zoneinfo import ZoneInfo

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from . import MailError
from .local import Keychain, digest
from .message import CONTROL, UNKNOWN

FIELDS = {
    "draft": set(), "save_draft": {"text", "revision"}, "discard_draft": {"revision", "confirm"},
    "wish": {"marked"}, "pair": {"address", "confirm"}, "unpair": {"confirm"},
}
TTL = 7 * 86400
PRAGUE = ZoneInfo("Europe/Prague")


class DraftKeychain(Keychain):
    service = "cz.samantha.mail.local-drafts.v1"


def retain_notes(notes, rows, now):
    """Prune orphaned work on removal, thread changes, and seven-day expiry."""
    changed = False
    for mid, entry in list(notes.get("drafts", {}).items()):
        if (entry["until"] <= now or not entry["thread"]
                or rows.get(mid, {}).get("thread") != entry["thread"]):
            del notes["drafts"][mid]
            changed = True
    if "wishes" in notes:
        kept = [mid for mid in notes["wishes"] if mid in rows]
        changed |= len(kept) != len(notes["wishes"])
        notes["wishes"] = kept
    return changed


def decorate(row, notes, mid, mailbox):
    """Expose display flags but no provider IDs, ciphertext or address book."""
    visible = dict(row)
    visible["can_write"] = bool(visible.pop("thread", ""))
    address = row["sender"].lower()
    safe = bool(row.get("pairable") and address and address == row["reply"].lower()
                and address != mailbox.lower())
    pinned = digest(address) in notes.get("owner_pins", ())
    verified = visible.pop("verified_direct", False)
    visible.pop("direct", None)
    owner = safe and pinned and bool(verified)
    paired = owner if pinned else safe and digest(address) in notes.get("paired", ())
    visible["is_owner"] = owner
    visible.update(pairable=safe, paired=paired, recipient=row["sender"] if paired else "",
                   wish=mid in notes.get("wishes", ()), drafted=mid in notes.get("drafts", {}))
    if paired:
        visible["warnings"] = [w for w in row["warnings"] if w != UNKNOWN]
    elif UNKNOWN not in visible["warnings"]:
        visible["warnings"] = [*row["warnings"], UNKNOWN]
    if address == mailbox.lower():
        visible["warnings"].append("Vlastní adresa schránky. Návrh není k dispozici.")
    # A date alone must never classify an email as a greeting.
    when = datetime.fromtimestamp(row["utc"], PRAGUE)
    visible["occasion"] = next((name for month, day, name in (
        (2, 6, "svátek"), (3, 14, "symbolické narozeniny"))
        if when.month == month and abs(when.day - day) <= 2), "")
    return visible


def _cipher(vault, *, create):
    try:
        try:
            secret = vault.load()
        except MailError as error:
            if error.code != "reauth" or not create:
                raise
            secret = secrets.token_hex(32)
            vault.store(secret)
        key = bytes.fromhex(secret)
        if len(key) != 32:
            raise ValueError
        return AESGCM(key)
    except (ValueError, MailError):
        raise MailError("draft_key") from None


def _binding(mailbox, mid, entry):
    return json.dumps(["samantha-mail-v1", digest(mailbox), mid, entry["thread"],
                       entry["revision"], entry["version"], entry["until"]]).encode()


def edit(action, values, *, mid, row, notes, mailbox, now, cipher):
    """Operate only on the current resolved message inside the service transaction."""
    if set(values) != FIELDS[action] or ("confirm" in values and values["confirm"] is not True):
        raise MailError("invalid")
    if action == "wish":
        if type(values["marked"]) is not bool:
            raise MailError("invalid")
        wishes = set(notes.get("wishes", ()))
        (wishes.add if values["marked"] else wishes.discard)(mid)
        notes["wishes"] = sorted(wishes)
        return {}
    if action in {"pair", "unpair"}:
        view = decorate(row, notes, mid, mailbox)
        paired = set(notes.get("paired", ()))
        fingerprint = digest(row["sender"].lower())
        if action == "pair":
            address = values["address"]
            if (not view["pairable"] or not isinstance(address, str)
                    or address.strip().lower() != row["sender"].lower() or len(paired) >= 250):
                raise MailError("pairing")
            paired.add(fingerprint)
        else:
            if not view["paired"]:
                raise MailError("pairing")
            paired.discard(fingerprint)
            if fingerprint in notes.get("owner_pins", ()):
                notes["owner_pins"].remove(fingerprint)
        notes["paired"] = sorted(paired)
        return {}
    if not row.get("thread"):
        raise MailError("expired")
    drafts = notes.get("drafts", {})
    old = drafts.get(mid, {})
    if old and old["thread"] != row["thread"]:
        raise MailError("conflict")
    if action == "draft":
        if not old:
            return dict(text="", version=0, revision="", until=0)
        try:
            sealed = base64.b64decode(old["box"], validate=True)
            text = cipher(False).decrypt(sealed[:12], sealed[12:], _binding(mailbox, mid, old)).decode()
        except (ValueError, InvalidTag, KeyError):
            raise MailError("draft_key") from None
        entry = old
    else:
        if values["revision"] != old.get("revision", ""):
            raise MailError("conflict")
        if action == "discard_draft":
            if not old:
                raise MailError("conflict")
            notes["drafts"] = {k: v for k, v in drafts.items() if k != mid}
            return {}
        text = values["text"]
        if (not isinstance(text, str) or not text.strip() or len(text) > 2000
                or len(text.encode("utf-8", "replace")) > 6000 or CONTROL.search(text)):
            raise MailError("invalid")
        entry = dict(thread=row["thread"], until=int(now) + TTL, version=old.get("version", 0) + 1,
                     revision=secrets.token_hex(16))
        nonce = secrets.token_bytes(12)
        sealed = cipher(not drafts).encrypt(nonce, text.encode(), _binding(mailbox, mid, entry))
        entry["box"] = base64.b64encode(nonce + sealed).decode("ascii")
        notes["drafts"] = {**drafts, mid: entry}
    return dict(text=text, version=entry["version"], revision=entry["revision"], until=entry["until"])


class Notebook:
    def __init__(self, vault=DraftKeychain):
        self.vault = vault
        self.reset_demo()

    def reset_demo(self):
        from .demo import KNOWN
        self.practice = {"paired": [digest(KNOWN)]}
        self.practice_key = AESGCM(AESGCM.generate_key(bit_length=256))

    def apply(self, action, values, data, mid, row, mailbox, now):
        demo = data["mode"] == "demo"
        notes = self.practice if demo else dict(data.get("notes", {}))
        result = edit(action, values, mid=mid, row=row, mailbox=mailbox, notes=notes, now=now,
                      cipher=lambda create: self.practice_key if demo else _cipher(self.vault(mailbox), create=create))
        if not demo:
            data["notes"] = notes
        return result
