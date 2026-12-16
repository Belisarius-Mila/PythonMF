"""One at-most-once writer, with separate records for receipts and final answers."""
import base64
import hashlib
import json
import re
import secrets
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser
from email.utils import formatdate

from app.file_persistence import atomic_write_json
from . import drafts, family, illustration, office, receipts, MailError
from .gmail import Writer
from .local import account, digest, read_private
from .message import headers, metadata, clean

FIELDS = {"preview_reply": {"revision"}, "approve_reply": {"approval", "confirm"}, "check_sent": set()}
ID = re.compile(r"<[a-zA-Z0-9._%+=$-]+@[a-zA-Z0-9.-]+>")


def signature(root):
    value = read_private(root / "account.json").get("signature")
    return (clean(value, 120) if isinstance(value, str) else "") or "Samantha · AI asistentka rodiny"


def reference(part):
    values = headers(part, "Message-ID")
    if len(values) != 1 or len(values[0]) > 255 or not ID.fullmatch(values[0]):
        raise MailError("unverified")
    return values[0]


def body_digest(message):
    if (any(len(message.get_all(key, [])) > 1 for key in
                   ("From", "To", "Cc", "Subject", "Message-ID", "In-Reply-To", "References"))
            or message.get_all("Bcc") or message.defects):
        raise MailError("unverified")
    values = [str(message.get(k, "")) for k in (
        "From","To","Cc","Subject","Message-ID","In-Reply-To","References")]
    text = message
    if message.is_multipart():
        parts = list(message.iter_parts())
        if message.get_content_type() != "multipart/mixed" or len(parts) != 2:
            raise MailError("unverified")
        text, attachment = parts
        allowed = {illustration.FILENAME:"image/jpeg", **office.OUTPUTS}
        name = attachment.get_filename()
        if (attachment.get_content_type() != allowed.get(name) or attachment.get_content_disposition() != "attachment"
                or attachment.is_multipart() or attachment.defects
                or len(attachment.get_all("Content-Disposition", [])) != 1
                or len(attachment.get_all("Content-Type", [])) != 1):
            raise MailError("unverified")
        raw = attachment.get_payload(decode=True)
        limit = illustration.MAX_JPEG if name == illustration.FILENAME else office.MAX_BYTES
        if not raw or len(raw) > limit or attachment.defects:
            raise MailError("unverified")
        values.append([allowed[name], name, hashlib.sha256(raw).hexdigest()])
    if text.get_content_type() != "text/plain" or text.is_multipart() or text.get_content_disposition():
        raise MailError("unverified")
    values.append(text.get_content().replace("\r\n","\n").rstrip("\n"))
    return digest(json.dumps(values))


def sent_matches(message, record, *, receipt_id):
    """Only a confirmed receipt may have a Gmail-assigned Message-ID."""
    if body_digest(message) == record["proof"]:
        return True
    actual = str(message.get("Message-ID", ""))
    if (not receipt_id or record.get("state") != "accepted"
            or record.get("receipt") not in (*receipts.KINDS, *receipts.QUESTIONS)
            or not ID.fullmatch(actual) or not actual.endswith("@mail.gmail.com>")
            or message.is_multipart() or message.get_all("Auto-Submitted") != ["auto-replied"]
            or message.get_all("X-Auto-Response-Suppress") != ["All"]
            or len(message.get_all("Date", [])) != 1 or message["Date"].defects
            or not message["Date"].datetime or not message["Date"].datetime.tzinfo):
        return False
    # Gmail can stamp the next second on acceptance. Only a pinned Gmail
    # message gets that allowance. Legacy receipts still require exact time.
    delay = message["Date"].datetime.timestamp() - record.get("receipt_date", record["utc"])
    pinned = record.get("gmail_id") == digest(receipt_id)
    if delay != 0 and not (delay == 1 and pinned):
        return False
    message.replace_header("Message-ID", "<" + record["message_id"] + ">")
    if body_digest(message) == record["proof"]:
        return True
    # Gmail can fold before the first reference or between references. compose()
    # always joins IDs with one space. Preserve every ID and its order.
    refs = str(message.get("References", ""))
    if not pinned or not refs or message["References"].defects:
        return False
    ids = re.split(r"[ \t]+", refs.strip(" \t"))
    if not 1 <= len(ids) <= 41 or any(len(v)>255 or not ID.fullmatch(v) for v in ids):
        return False
    message.replace_header("References", " ".join(ids))
    return body_digest(message) == record["proof"]


def compose(mailbox, row, part, text, copy, op, now, auto, *, picture=None, document=None):
    original = reference(part)
    refs = headers(part, "References")
    previous = refs[0].split() if len(refs)==1 else []
    if len(refs)>1 or len(previous)>40 or any(not ID.fullmatch(v) or len(v)>255 for v in previous):
        raise MailError("unverified")
    if (not text.strip() or len(text)>2000 or drafts.CONTROL.search(text)
            or not family.ADDRESS.fullmatch(row["sender"].lower())):
        raise MailError("invalid")
    msg = EmailMessage(policy=policy.SMTP)
    msg["From"], msg["To"] = mailbox, row["sender"]
    if copy:
        msg["Cc"] = copy
    msg["Date"] = formatdate(now, usegmt=True)
    msg["Message-ID"] = f"<sami.{op}@{mailbox.split('@')[1]}>"
    msg["Subject"] = row["subject"] if row["subject"].lower().startswith("re:") else "Re: " + row["subject"]
    msg["In-Reply-To"] = original
    msg["References"] = " ".join([*previous, original])
    if auto:
        msg["Auto-Submitted"] = "auto-replied"
        msg["X-Auto-Response-Suppress"] = "All"
    msg.set_content(text, charset="utf-8", cte="base64")
    if picture is not None:
        if not picture.startswith(b"\xff\xd8\xff") or len(picture) > illustration.MAX_JPEG:
            raise MailError("unverified")
        msg.add_attachment(picture, maintype="image", subtype="jpeg", filename=illustration.FILENAME)
        msg.set_boundary("samantha-" + op)
    if document is not None:
        name, raw = document
        if (copy or not auto or picture is not None or name not in office.OUTPUTS
                or not isinstance(raw,bytes) or not 0 < len(raw) <= office.MAX_BYTES):
            raise MailError("unverified")
        kind, sub = office.OUTPUTS[name].split("/")
        msg.add_attachment(raw, maintype=kind, subtype=sub, filename=name)
        msg.set_boundary("samantha-" + op)
    wire = msg.as_bytes()
    return dict(raw=base64.urlsafe_b64encode(wire).decode(), threadId=row["thread"]), msg


class Delivery:
    def __init__(self, factory=Writer):
        self.factory = factory
        self.pending = {}

    @staticmethod
    def records(mail):
        return read_private(mail.root / "deliveries.json", default={})

    @staticmethod
    def key(data, mid, *, receipt=False):
        return digest(("receipt:" if receipt else "") + data["owner"] + ":" + mid)

    def ready(self, mail, data):
        if (data["mode"] != "live" or not data["connected"] or data["paused"] or not data.get("outgoing")
                or data["error"] or data["strict"] or mail.clock() < data["retry"]):
            raise MailError("outbox")
        writer = self.factory(mail.root, account(mail.root), mail.stop)
        try:
            writer.ready()
        except MailError:
            raise MailError("outbox") from None
        return writer

    @staticmethod
    def _matching_sent(writer, record, *, receipt_id=None):
        if receipt_id and record.get("gmail_id") and record["gmail_id"] != digest(receipt_id):
            return None
        sent = writer.sent(record["message_id"], gmail_id=receipt_id)
        if (sent and (receipt_id is None or sent.get("id") == receipt_id)
                and "SENT" in sent["labelIds"] and digest(sent["threadId"]) == record["thread"]):
            msg = BytesParser(policy=policy.default).parsebytes(base64.urlsafe_b64decode(sent["raw"]+"==="))
            # Unknown sends require the exact original ID, even for receipts.
            if sent_matches(msg, record, receipt_id=receipt_id):
                return sent
        return None

    def source(self, mail, data, mid, writer, *, auto, receipt=False, prior=None, picture=False):
        mailbox = account(mail.root)
        original = data["rows"][mid]
        current = writer.message(mid)
        row = metadata(current)
        if row and (picture or family.owner(data, row)):
            row["verified_direct"] = receipts.direct(current, row, mailbox)
            if not row["verified_direct"]:
                raise MailError("unverified")
        if (not row or current["id"] != mid or not row["thread"]
                or any(row[k] != original.get(k) for k in ("thread","sender","reply","utc","subject"))
                or (not receipt and not drafts.decorate(row, data["notes"], mid, mailbox)["paired"])):
            raise MailError("changed")
        part = current["payload"]
        reference(part)
        if receipt:
            if (not auto or not receipts.permits(data, mid, row, mailbox, mail.clock())
                    or not receipts.direct(current, row, mailbox)):
                raise MailError("unverified")
        elif auto and (not family.permits(data, mid, row, mailbox, mail.clock())
                       or not family.authenticated(part, row["sender"], mailbox)):
            raise MailError("unverified")
        tail = [mid]
        if prior and prior["state"] == "accepted":
            # Only our exact receipt may follow the original. Never bypass a newer reply.
            thread = writer.thread(row["thread"])
            last = thread.get("messages", [])[-2:]
            if (thread["id"] != row["thread"] or len(last) != 2 or last[0]["id"] != mid
                    or not last[1].get("id") or last[1]["id"] == mid
                    or not self._matching_sent(writer, prior, receipt_id=last[1]["id"])):
                raise MailError("changed")
            tail.append(last[1]["id"])
        # Recheck after fetching the receipt, in case another reply arrived.
        thread = writer.thread(row["thread"])
        if (thread["id"] != row["thread"]
                or [msg["id"] for msg in thread.get("messages", [])[-len(tail):]] != tail):
            raise MailError("changed")
        return row, part, family.copy_for(mail.root, data, row)

    def apply(self, mail, data, action, mid, fields):
        if (set(fields) != FIELDS[action] or ("confirm" in fields and fields["confirm"] is not True)
                or data["mode"] != "live" or mail.clock() >= mail.session_until):
            raise MailError("invalid")
        writer = self.ready(mail, data)
        ledger = self.records(mail)
        key = self.key(data, mid)
        prior = ledger.get(self.key(data, mid, receipt=True))
        if action == "check_sent":
            record = ledger.get(key) or prior or {}
            if record.get("state") != "unknown":
                raise MailError("invalid")
            if self._matching_sent(writer, record):
                record["state"] = "accepted"
                atomic_write_json(mail.root / "deliveries.json", ledger)
            return {}
        if key in ledger or (prior and prior["state"] == "unknown"):
            raise MailError("duplicate")
        row, part, copy = self.source(mail, data, mid, writer, auto=False, prior=prior)
        mailbox = account(mail.root)
        draft = mail.notebook.apply("draft", {}, data, mid, row, mailbox, mail.clock())
        if not draft["revision"]:
            raise MailError("conflict")
        now = int(mail.clock())
        if action == "preview_reply":
            if fields["revision"] != draft["revision"]:
                raise MailError("conflict")
            op, created = secrets.token_hex(16), now
        else:
            pending = self.pending.pop(key, None)
            if (not pending or pending.get("ref") != mail._ref(data, mid) or now >= pending["until"]
                    or pending["revision"] != draft["revision"] or not isinstance(fields["approval"], str)
                    or not secrets.compare_digest(pending["approval"], fields["approval"])):
                raise MailError("expired")
            op, created = pending["op"], pending["created"]
        envelope, msg = compose(mailbox, row, part, draft["text"], copy, op, created, False)
        proof = digest(json.dumps(envelope))
        if action == "preview_reply":
            token = secrets.token_urlsafe(32)
            self.pending[key] = dict(ref=mail._ref(data, mid), revision=draft["revision"], approval=token,
                                     op=op, created=created, until=now+300, proof=proof)
            return dict(approval=token, until=now+300, recipient=row["sender"], copy=copy,
                        subject=str(msg["Subject"]), text=draft["text"])
        if proof != pending["proof"] or mail.clock() >= mail.session_until:
            raise MailError("changed")
        self.dispatch(mail, data, mid, writer, envelope, msg, ledger)
        return {}

    def automatic(self, mail, data, mid, text, *, receipt=""):
        ledger = self.records(mail)
        if self.key(data, mid) in ledger or self.key(data, mid, receipt=True) in ledger:
            raise MailError("duplicate")
        writer = self.ready(mail, data)
        row, part, copy = self.source(mail, data, mid, writer, auto=True, receipt=bool(receipt))
        if receipt in receipts.QUESTIONS and (text or copy or not family.owner(data,row) or family.member(data,row)):
            raise MailError("unverified")
        if (text and not copy) or (not text and not receipt):
            raise MailError("family")
        extra = {}
        if receipt:
            extra = receipts.guard(ledger, row, reference(part), mail.clock())
            if text:
                if receipt != "message":
                    raise MailError("invalid")
                text = "Zprávu jsem dostala.\n\n" + text
            else:
                text = receipts.text(receipt, bool(copy))
                extra["receipt"] = receipt
        # A custom family signature may contain private contact information.
        footer = signature(mail.root) if copy else "Samantha · AI asistentka"
        envelope, msg = compose(account(mail.root), row, part, text + "\n\n" + footer, copy,
                                secrets.token_hex(16), int(mail.clock()), True)
        return self.dispatch(mail, data, mid, writer, envelope, msg, ledger, **extra)

    def dispatch(self, mail, data, mid, writer, envelope, msg, ledger, **extra):
        # Caller holds the mailbox transaction, including during this single POST.
        key = self.key(data, mid, receipt="receipt" in extra)
        if key in ledger or mail.stop.is_set():
            raise MailError("cancelled")
        record = dict(state="unknown", utc=int(mail.clock()), message_id=str(msg["Message-ID"])[1:-1],
                      proof=body_digest(msg), thread=digest(envelope["threadId"]), **extra)
        if "receipt" in extra:
            record["receipt_date"] = int(msg["Date"].datetime.timestamp())
        ledger[key] = record
        if len(json.dumps(ledger, indent=2)) >= 1_990_000:
            raise MailError("limit")
        path = mail.root / "deliveries.json"
        atomic_write_json(path, ledger)
        try:
            state = writer.send(envelope)
        except Exception:
            return "unknown"
        if state in {"accepted","failed"}:
            record["state"] = state
            if state == "accepted" and isinstance(getattr(writer, "accepted_id", None), str):
                record["gmail_id"] = digest(writer.accepted_id)
            atomic_write_json(path, ledger)
        return record["state"]
