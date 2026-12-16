"""One-shot image work for verified contacts. Never import an attachment or path."""
import base64
import json
import secrets
import threading

from app.file_persistence import atomic_write_json, exclusive_file_lock
from . import delivery, family, hourly, illustration, terra, MailError
from .local import account, digest

FIELDS = {"picture_start": {"brief", "confirm"}, "picture_preview": set(),
          "picture_send": {"approval", "confirm"}}
AUTO_LIMIT = 3


def setup(data, root):
    """Enumerate exactly the contacts that could receive a generated reply."""
    owners, members, copy = [], [], ""
    pins = set(data.get("notes", {}).get("owner_pins", ()))
    if pins:
        addresses = family.owner_preview(root)["addresses"]
        owners = [v for v in addresses if digest(v) in pins]
        if len(owners) != len(pins):
            raise MailError("pairing")
    if data.get("family"):
        group = family.preview(root)
        if group["fingerprint"] != data["family"]["fingerprint"]:
            raise MailError("family")
        members, copy = group["members"], group["copy"]
    if not (owners or members) or set(owners).intersection(members):
        raise MailError("pairing")
    return dict(owners=owners, members=members, copy=copy, limit=AUTO_LIMIT, window_seconds=hourly.HOUR,
                fingerprint=digest(json.dumps([data["owner"], owners, members, copy, AUTO_LIMIT, hourly.HOUR])))


def enable(mail, data, fingerprint, limit, window_seconds):
    if (limit != AUTO_LIMIT or window_seconds != hourly.HOUR
            or not hourly.active(data) or not data.get("receipts") or not data.get("outgoing")
            or data.get("pictures") or setup(data, mail.root)["fingerprint"] != fingerprint):
        raise MailError("invalid")
    data["pictures"] = dict(fingerprint=fingerprint, since=mail.clock(), generation=secrets.token_hex(16))


def entry_for(data, mid):
    return data.get("terra", {}).get("entries", {}).get(digest(mid), {})


def authority(data, mid):
    return digest(json.dumps([data["owner"], data["terra"]["consent"], hourly.binding(data, mid),
                              data.get("picture_epoch")]))


class Pictures:
    """A claim is durable before generation. Candidate bytes live only in RAM."""
    def __init__(self, generate=illustration.generate):
        self.generate = generate
        self.cache = {}
        self.running = set()
        self.worker = threading.Lock()

    def prune(self, data, now):
        active = {item["token"] for mid in data["rows"]
                  if (item := entry_for(data, mid).get("picture"))
                  and item["state"] == "ready" and item["utc"] + 3600 > now}
        for token in tuple(self.cache):
            if token not in active:
                self.cache.pop(token, None)

    def status(self, data, mid, now):
        item = entry_for(data, mid).get("picture", {})
        token = item.get("token")
        if not token:
            return ""
        if item["state"] == "running" and token not in self.running:
            return "unknown"
        if item["state"] == "ready" and (token not in self.cache or item["utc"] + 3600 <= now):
            self.cache.pop(token, None)
            return "expired"
        return item["state"]

    def verify(self, mail, data, mid, automatic, *, token=None):
        row = data["rows"].get(mid)
        e = entry_for(data, mid)
        if (not row or not hourly.active(data) or not data.get("outgoing")
                or not e.get("task") or e.get("closed") or e.get("work_status") or e.get("state") != "ready"
                or e.get("thread") != row["thread"] or not row["pairable"]
                or mail.clock() >= e["until"] or data.get("notes", {}).get("drafts", {}).get(mid)
                or not (family.owner(data, row) or family.member(data, row))):
            raise MailError("unverified")
        if token:
            item = e.get("picture", {})
            if (item.get("token") != token or item["state"] not in {"running","ready"}
                    or item["authority"] != authority(data, mid)
                    or item["utc"] + 3600 <= mail.clock()):
                raise MailError("changed")
        if automatic:
            cfg = data.get("pictures")
            if (not cfg or not data.get("receipts") or not e.get("image") or not e.get("safe_image")
                    or not cfg["since"] < row["utc"] <= mail.clock() < row["utc"] + 7200
                    or setup(data, mail.root)["fingerprint"] != cfg["fingerprint"]):
                raise MailError("unverified")
        return e

    def source(self, mail, data, mid, automatic):
        out = mail.outbox
        ledger = out.records(mail)
        prior = ledger.get(out.key(data, mid, receipt=True))
        if (out.key(data, mid) in ledger or (prior and prior["state"] != "accepted")
                or (automatic and (not prior or prior.get("receipt") != "solution"))):
            raise MailError("duplicate")
        writer = out.ready(mail, data)
        row, part, copy = out.source(mail, data, mid, writer, auto=False, prior=prior, picture=True)
        if bool(copy) == family.owner(data, row):
            raise MailError("unverified")
        return ledger, writer, row, part, copy

    def reserve(self, mail, data, mid, brief, automatic=False):
        entry = self.verify(mail, data, mid, automatic)
        if entry.get("picture") or not terra.safe_brief(brief):
            raise MailError("invalid")
        now = mail.clock()
        self.prune(data, now)
        if (self.running and not automatic) or len(self.cache) + len(self.running) >= 8:
            raise MailError("busy")
        if automatic:
            recent = [t for t in data.get("picture_attempts", []) if now - t < hourly.HOUR]
            if len(recent) >= AUTO_LIMIT:
                raise MailError("limit")
        self.source(mail, data, mid, automatic)
        if automatic:
            data["picture_attempts"] = [*recent, now]
        token = secrets.token_hex(16)
        entry["picture"] = dict(state="running", utc=now, token=token, authority=authority(data, mid))
        return mid, token, automatic, brief.strip(), data["terra"]["binding"]

    def after_receipt(self, mail, mid, consent, expected):
        """Called only on the current live turn. Failed or stale work stays open."""
        try:
            with exclusive_file_lock(mail.root / "transaction", timeout=10):
                data = mail._load()
                if (not data.get("pictures") or data["terra"]["consent"] != consent
                        or not entry_for(data, mid).get("safe_image") or hourly.binding(data, mid) != expected):
                    return
                assessment = mail.reviewer.detail(data, mid, account(mail.root)).get("assessment", {})
                job = self.reserve(mail, data, mid, assessment.get("image_brief"), automatic=True)
                atomic_write_json(mail.path, data)
            self.launch(mail, job)
        except Exception:
            # No automatic retry or fallback to a different recipient.
            return

    def launch(self, mail, job):
        token = job[1]
        self.running.add(token)
        try:
            mail.start(lambda: self.run(mail, *job))
        except Exception:
            self.running.discard(token)
            raise MailError("storage") from None

    def run(self, mail, mid, token, automatic, brief, binding):
        def check():
            self.verify(mail, mail._load(), mid, automatic, token=token)
        try:
            # Serialize generation, not the mailbox. Re-check consent after waiting.
            with self.worker:
                check()
                caption, picture = self.generate(mail.reviewer.driver, binding, brief, check)
            with exclusive_file_lock(mail.root / "transaction", timeout=40):
                data = mail._load()
                e = self.verify(mail, data, mid, automatic, token=token)
                if e["picture"]["state"] != "running":
                    return
                self.cache[token] = (caption, picture)
                e["picture"]["state"] = "ready"
                atomic_write_json(mail.path, data)
                if automatic:
                    self.deliver(mail, data, mid, "auto", {})
        except Exception:
            # An interrupted generation has no safe repeat. Preserve a verified candidate
            # for manual review if only the final send checks failed.
            try:
                with exclusive_file_lock(mail.root / "transaction", timeout=10):
                    data = mail._load()
                    item = entry_for(data, mid).get("picture", {})
                    if item.get("token") == token and item["state"] == "running":
                        item["state"] = "unknown"
                        atomic_write_json(mail.path, data)
            except Exception:
                pass  # The durable claim still prevents a replay.
        finally:
            self.running.discard(token)

    def deliver(self, mail, data, mid, action, fields):
        automatic = action == "auto"
        item = entry_for(data, mid).get("picture", {})
        token = item.get("token")
        if not token or item["state"] != "ready" or token not in self.cache:
            raise MailError("expired")
        self.verify(mail, data, mid, automatic, token=token)
        caption, image = self.cache[token]
        ledger, writer, row, part, copy = self.source(mail, data, mid, automatic)
        box = account(mail.root)
        greeting = "Ahoj Mílo," if family.owner(data, row) else "Ahoj,"
        text = greeting + "\n\n" + caption + "\n\n" + delivery.signature(mail.root)
        envelope, msg = delivery.compose(box, row, part, text, copy, token, item["utc"], automatic, picture=image)
        proof = digest(json.dumps(envelope))
        key = mail.outbox.key(data, mid)
        now = mail.clock()
        if not automatic:
            if now >= mail.session_until:
                raise MailError("expired")
            if action == "picture_preview":
                approval = secrets.token_urlsafe(32)
                mail.outbox.pending[key] = dict(picture=token, approval=approval, proof=proof, until=now+300)
                return dict(approval=approval, recipient=row["sender"], copy=copy, text=text,
                            subject=str(msg["Subject"]), jpeg=base64.b64encode(image).decode())
            pending = mail.outbox.pending.pop(key, {})
            if (action != "picture_send" or pending.get("picture") != token or pending["proof"] != proof
                    or now >= pending["until"] or not isinstance(fields.get("approval"), str)
                    or not secrets.compare_digest(pending["approval"], fields["approval"])):
                raise MailError("changed")
        result = mail.outbox.dispatch(mail, data, mid, writer, envelope, msg, ledger)
        self.cache.pop(token, None)
        item["state"] = result
        if automatic:
            atomic_write_json(mail.path, data)
        return {}
