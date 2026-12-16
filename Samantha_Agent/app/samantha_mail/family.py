"""Owner-pinned correspondents. Neither a display name nor model output can select an address."""
import json
import re
import secrets

from . import MailError, ROOT
from .drafts import decorate
from .local import account, digest, private_directory, read_private
from .message import address, headers

ADDRESS = re.compile(r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z0-9-]+")
CONFIG = "family.json"


def roster(names, owner, contacts=None):
    """Terminal setup only. Resolve four unambiguous aliases against the private address book."""
    from app.messages.outbound import DEFAULT_CONTACTS_PATH, _load_contacts, _normalize_name
    if contacts is None:
        contacts = _load_contacts(DEFAULT_CONTACTS_PATH)
    if len(names) != 3:
        raise MailError("family")
    addresses = []
    for name in [*names, owner]:
        matches = [c for c in contacts if _normalize_name(name) in {
            _normalize_name(v) for v in [c.get("name", ""), *c.get("aliases", [])] if isinstance(v, str) and v}]
        if len(matches) != 1 or not isinstance(matches[0].get("email"), str):
            raise MailError("family")
        addresses.append(matches[0]["email"].strip().lower())
    return dict(members=addresses[:3], copy=addresses[3])


def check(group, mailbox):
    if not isinstance(group, dict) or set(group) != {"members","copy"} or not isinstance(group["members"], list):
        raise MailError("family")
    values = [*group["members"], group["copy"]]
    if (len(values) != 4 or any(not isinstance(v, str) or not ADDRESS.fullmatch(v) or len(v)>254 for v in values)
            or len(set(values + [mailbox.lower()])) != 5):
        raise MailError("family")
    return digest(json.dumps([mailbox, values]))


def register(names, owner, *, confirmed=False, root=ROOT):
    """Pin only the addresses selected by the owner. Never enable the writer here."""
    from app.file_persistence import atomic_write_json, exclusive_file_lock
    if confirmed is not True:
        raise MailError("invalid")
    private_directory(root)
    group = roster(names, owner)
    with exclusive_file_lock(root / "transaction"):
        check(group, account(root))
        path = root / CONFIG
        if path.exists() and read_private(path) != group:
            raise MailError("conflict")
        atomic_write_json(path, group)


def preview(root):
    group = read_private(root / CONFIG, default={})
    return {**group, "fingerprint":check(group, account(root))}


def owner_preview(root):
    """Local account addresses only. The HTTP client never supplies an alias."""
    from app.email.config import EmailConfigError, load_icloud_mail_config, load_seznam_mail_config
    mailbox = account(root)
    addresses = set()
    members = []
    if (root / CONFIG).exists():
        group = preview(root)
        addresses.add(group["copy"])
        members = group["members"]
    for load in (load_icloud_mail_config, load_seznam_mail_config):
        try:
            addresses.add(load().address.lower())
        except EmailConfigError:
            continue
    if not addresses or any(not ADDRESS.fullmatch(v) or len(v)>254 or v in [mailbox, *members]
                            for v in addresses):
        raise MailError("pairing")
    values = sorted(addresses)
    return dict(addresses=values, fingerprint=digest(json.dumps([mailbox, values])))


def enable_owners(data, root, fingerprint):
    setup = owner_preview(root)
    if setup["fingerprint"] != fingerprint or not data.get("connected"):
        raise MailError("pairing")
    data.setdefault("notes", {})["owner_pins"] = [digest(v) for v in setup["addresses"]]


def owner(data, row):
    return digest(row["sender"].lower()) in data.get("notes", {}).get("owner_pins", ())


def enable(data, root, fingerprint, now):
    group = preview(root)
    if (group["fingerprint"] != fingerprint or not data.get("outgoing") or not data.get("terra")
            or data.get("family") or data["paused"] or data["strict"] or not data["connected"]):
        raise MailError("family")
    pins = [digest(v) for v in group["members"]]
    notes = data.setdefault("notes", {})
    if set(pins).intersection(notes.get("owner_pins", ())):
        raise MailError("family")
    notes["paired"] = sorted(set(notes.get("paired", ())) | set(pins))
    data["family"] = dict(fingerprint=fingerprint, pins=pins, since=now, generation=secrets.token_hex(16))


def member(data, row):
    return digest(row["sender"].lower()) in data.get("family", {}).get("pins", ())


def copy_for(root, data, row):
    if not member(data, row):
        return ""
    group = preview(root)
    if data["family"]["fingerprint"] != group["fingerprint"] or row["sender"].lower() not in group["members"]:
        raise MailError("family")
    return group["copy"]


def authenticated(part, sender, mailbox):
    """Require one direct message and Gmail's own aligned DMARC and DKIM results."""
    delivered = [value.strip().lower() for value in headers(part, "Delivered-To")]
    if (address(part, "To")[1].lower() != mailbox or delivered != [mailbox]
            or any(headers(part, name) for name in ("Cc", "Bcc", "Resent-From", "List-Post",
                                                     "X-Auto-Response-Suppress"))
            or headers(part, "Return-Path") == ["<>"]):
        return False
    results = headers(part, "Authentication-Results")
    if len(results) != 1 or len(results[0]) > 4096:
        return False
    fields = [v.strip().lower() for v in results[0].split(";")]
    if fields[0] != "mx.google.com":
        return False
    domain = re.escape(sender.rpartition("@")[2].lower())
    return (any(re.match(r"dmarc=pass\b", v) and re.search(r"\bheader\.from="+domain+r"(?:\s|$)", v)
                for v in fields[1:])
            and any(re.match(r"dkim=pass\b", v) and re.search(
                r"\bheader\.(?:d=|i=[^\s@]*@)"+domain+r"(?:\s|$)", v) for v in fields[1:]))


def permits(data, mid, row, mailbox, now):
    return (data.get("outgoing") and member(data, row) and data["family"]["since"] < row["utc"] <= now
            and now - row["utc"] < 2 * 3600
            and not data.get("notes", {}).get("drafts", {}).get(mid)
            and decorate(row, data["notes"], mid, mailbox)["paired"])
