"""One local mailbox, single-flight refresh and explicitly authorized review."""
import hmac
import secrets
import threading
import time

from app.file_persistence import FileLockTimeoutError, atomic_write_json, exclusive_file_lock
from . import delivery, demo, documents, drafts, family, hourly, pictures, MailError, MAX_PREVIEW_JSON, ROOT
from .gmail import Gmail
from .local import Keychain, account, digest, private_directory, read_private
from .message import in_inbox, preview
from .sync import current, retain, synchronize

BLOCKED = {"account", "scope", "consent", "state", "reauth", "keychain", "client", "private"}
JOBS = {"connect", "refresh", "more", "connect_writer"}
CONTROLS = {"terra_enable": {"confirm","training_off"}, "family_preview": set(),
            "owners_preview": set(), "owners_on": {"fingerprint","confirm"}, "owners_off": set(),
            "open_task": {"confirm"},
            "pictures_preview": set(), "pictures_on": {"fingerprint","limit","window_seconds","confirm"},
            "pictures_off": set(),
            **pictures.FIELDS,
            **documents.FIELDS,
            "family_on": {"fingerprint","confirm"}, "family_off": set(), "writer_off": set(),
            "receipts_on": {"confirm"}, "receipts_off": set(), "dismiss_review": set()}
AUTOMATIONS = ("family", "receipts")
INTERACTIVE = set(drafts.FIELDS) | set(delivery.FIELDS) | set(CONTROLS) | {"terra_disable"}
ACTIONS = JOBS | INTERACTIVE | {"demo", "live", "disable", "pause", "resume", "disconnect", "clear",
                  "strict", "content", "open", "terra_enable", "terra_disable"}


def empty():
    return dict(mode="disabled", connected=False, paused=True, strict=True, error="", rows={},
                last=0, due=0, retry=0, audit=[], page="", cursor="", notes={})


def background(target):
    threading.Thread(target=target, name="samantha-mail", daemon=True).start()


class MailService:
    def __init__(self, root=ROOT, *, clock=time.time, start=background, provider=Gmail, vault=Keychain,
                 draft_vault=drafts.DraftKeychain, reviewer=None, outbox=None):
        self.root, self.clock, self.start = root, clock, start
        self.path = root / "index.json"
        self.provider, self.vault = provider, vault
        self.notebook = drafts.Notebook(draft_vault)
        self.reviewer = reviewer or hourly.Hourly()
        self.outbox = outbox or delivery.Delivery()
        self.pictures = pictures.Pictures()
        self.session_until = 0
        self.guard = threading.Lock()
        self.idle = threading.Event()
        self.idle.set()
        self.stop = threading.Event()
        self.api = None
        self.busy = self.failure = ""
        self.next_check = self.hold_until = 0
        self.salt = secrets.token_bytes(32)

    def _load(self):
        private_directory(self.root)
        data = read_private(self.path, default=empty())
        if data.get("owner") and data["owner"] != digest(account(self.root)):
            raise MailError("account")
        return data

    def _ref(self, data, mid):
        identity = [data["mode"], data.get("owner", ""), data.get("generation", ""), mid]
        if data["mode"] == "live":
            identity.append(data["rows"][mid].get("thread", ""))
        return hmac.digest(self.salt, "|".join(identity).encode(), "sha256").hex()

    def status(self):
        busy = self.busy
        data = self._load()
        retain(data, self.clock())
        mode = data["mode"]
        result = dict(mode=mode, busy=busy, error=self.failure, rows=[])
        if mode == "disabled":
            return result
        if mode == "demo":
            rows = demo.rows(data["demo_at"])
            notes = self.notebook.practice
            drafts.retain_notes(notes, rows, self.clock())
            result.update(last=data["demo_at"], mailbox=demo.ADDRESS)
        else:
            rows = data["rows"]
            notes = data.get("notes", {})
            ledger = self.outbox.records(self)
            result.update(outgoing=bool(data.get("outgoing")), family=bool(data.get("family")),
                          owners=bool(notes.get("owner_pins")), pictures=bool(data.get("pictures")),
                          documents=bool(data.get("documents")),
                          documents_upgrade=documents.needs_upgrade(data),
                          receipts=bool(data.get("receipts")),
                          writer_error=data.get("writer_error", ""))
            if state := data.get("terra"):
                result["terra"] = dict(checked=state["checked"], next=hourly.next_check(state),
                                       error=state["error"], reading=bool(self.reviewer.current))
            result.update(mailbox=account(self.root), connected=data["connected"], paused=data["paused"],
                          strict=data["strict"], last=data["last"], more=bool(data["page"]),
                          error=self.failure or data["error"], blocked=data["error"] in BLOCKED,
                          retry=data["retry"] if data["retry"] > self.clock() else 0)
        result["rows"] = [dict(drafts.decorate(row, notes, mid, result["mailbox"]),
                               picture=self.pictures.status(data, mid, self.clock()),
                               relative=family.member(data, row),
                               **(self.reviewer.flags(data, mid, ledger.get(self.outbox.key(data, mid), {}),
                                                      ledger.get(self.outbox.key(data, mid, receipt=True), {}))
                                  if mode == "live" and data.get("owner") else {"review": ""}),
                               ref=self._ref(data, mid)) for mid, row in rows.items()]
        return result

    def tick(self):
        """Called from the existing server loop. No network or Keychain work here."""
        now = self.clock()
        if now < self.next_check or self.busy:
            return
        self.next_check = now + 15
        try:
            if not self.path.exists():
                return
            data = self._load()
            if retain(data, now):
                with exclusive_file_lock(self.root / "transaction", timeout=0):
                    data = self._load()
                    retain(data, now)
                    atomic_write_json(self.path, data)
            if self.pictures.cache:
                # Do not expire a newly created candidate using an older snapshot.
                with exclusive_file_lock(self.root / "transaction", timeout=0):
                    self.pictures.prune(self._load(), now)
            if (data["mode"] == "live" and data["connected"] and not data["paused"]
                    and data["error"] not in BLOCKED and now >= data["retry"]):
                # A regular idle poll just before a boundary must not defer that check.
                if hourly.active(data):
                    deadline = hourly.next_check(data["terra"])
                    if deadline > now:
                        self.next_check = min(self.next_check, deadline)
                if now >= self.hold_until and (now >= data["due"] or hourly.due(data, now)):
                    self.command("refresh", scheduled=True)
                else:
                    self.reviewer.schedule(self, data)
        except Exception:
            self.failure = "storage"

    def command(self, action, ref="", *, scheduled=False, fields=None):
        if action == "connect_writer" and (fields or {}).get("confirm") is not True:
            raise MailError("invalid")
        if action not in ACTIONS and not (scheduled and action in {"terra_prepare","auto_reply"}):
            raise MailError("invalid")
        if self.busy and action in {"disable","disconnect","pause","clear","strict","terra_disable",
                                    "family_off","receipts_off","writer_off"}:
            self.stop.set()
            if not self.idle.wait(35):
                raise MailError("busy")
        with self.guard:
            if self.busy:
                if action == "refresh" and self.busy in {"refresh", "more"}:
                    return {}
                raise MailError("busy")
            self.idle.clear()
            self.stop.clear()
            self.busy, self.failure = action, ""
        if action in JOBS:
            try:
                self.start(lambda: self._run(action, ref, scheduled))
            except Exception:
                self._finish()
                raise
            return {}
        return self._run(action, ref, scheduled, fields)

    def _finish(self):
        with self.guard:
            self.busy = ""
            self.idle.set()

    def _run(self, action, ref, scheduled, fields=None):
        interactive = action in INTERACTIVE
        try:
            if action in JOBS - {"connect_writer"}:
                # Even a failed atomic write must not trigger a fast retry loop.
                self.hold_until = self.clock() + 300
            private_directory(self.root)
            with exclusive_file_lock(self.root / "transaction", timeout=0):
                response = self._transaction(action, ref, scheduled, fields)
            if action == "picture_start":
                self.pictures.launch(self, response)
                return {}
            return response
        except FileLockTimeoutError:
            if interactive:
                raise MailError("busy") from None
            self.failure = "busy"
        except MailError as error:
            if interactive:
                raise
            self.failure = error.code
        except Exception:
            if interactive:
                raise MailError("storage") from None
            self.failure = "storage"
            self.api = None
        finally:
            self._finish()
        return {}

    def _transaction(self, action, ref, scheduled, fields=None):
        old = self._load()
        now = self.clock()
        retain(old, now)
        data, response, code = dict(old), {}, ""
        try:
            if action in {"disable","disconnect","pause","clear","strict","terra_disable","family_on",
                          "family_off","receipts_on","receipts_off","writer_off","unpair","pair","connect_writer",
                          "owners_on","owners_off","open_task","pictures_on","pictures_off","dismiss_review",
                          "picture_start","save_draft","discard_draft"}:
                self.outbox.pending.clear()
            if action in CONTROLS and (data["mode"] != "live" or set(fields or {}) != CONTROLS[action]
                    or ("confirm" in CONTROLS[action] and fields["confirm"] is not True)):
                raise MailError("invalid")
            if action == "documents_preview":
                response = documents.setup(data,self.root)
            elif action == "documents_on":
                documents.enable(self,data,fields)
            elif action == "documents_off":
                data.pop("documents",None)
            elif action in pictures.FIELDS:
                if now >= self.session_until:
                    raise MailError("expired")
                mid, _ = self._resolve(data, ref)
                if action == "picture_start":
                    response = self.pictures.reserve(self, data, mid, fields["brief"])
                else:
                    response = self.pictures.deliver(self, data, mid, action, fields)
            elif action == "pictures_preview":
                response = pictures.setup(data, self.root)
            elif action == "pictures_on":
                pictures.enable(self, data, fields["fingerprint"], fields["limit"], fields["window_seconds"])
            elif action == "pictures_off":
                data.pop("pictures", None)
            elif action in delivery.FIELDS:
                mid, _ = self._resolve(data, ref)
                response = self.outbox.apply(self, data, action, mid, fields or {})
            elif action in {"dismiss_review", "open_task"}:
                mid, _ = self._resolve(data, ref)
                entry = data.get("terra", {}).get("entries", {}).get(digest(mid))
                if not entry or (entry["state"] != "ready" and not entry.get("task")):
                    raise MailError("expired")
                if action == "open_task":
                    if (entry.get("thread") != data["rows"][mid].get("thread")
                            or self.outbox.key(data, mid) in self.outbox.records(self)):
                        raise MailError("changed")
                    entry.update(task=True, closed=False, manual=True)
                else:
                    entry["closed"] = True
                    item = entry.get("picture", {})
                    if item.get("state") in {"running", "ready"}:
                        item["state"] = "expired"
                        self.pictures.cache.pop(item["token"], None)
            elif action == "owners_preview":
                response = family.owner_preview(self.root)
            elif action == "owners_on":
                family.enable_owners(data, self.root, fields["fingerprint"])
            elif action == "owners_off":
                data.get("notes", {}).pop("owner_pins", None)
            elif action == "family_preview":
                response = family.preview(self.root)
            elif action == "family_on":
                family.enable(data, self.root, fields["fingerprint"], now)
            elif action == "family_off":
                data.pop("family", None)
            elif action == "receipts_on":
                if (not hourly.active(data) or not data.get("outgoing") or data.get("receipts")
                        or data.get("writer_error") or now < data["retry"]):
                    raise MailError("outbox")
                data["receipts"] = dict(since=now, generation=secrets.token_hex(16))
            elif action == "receipts_off":
                data.pop("receipts", None)
            elif action == "writer_off":
                self._forget_writer(data)
            elif action == "auto_reply":
                self.reviewer.reply(self, data, ref, fields)
            elif action == "terra_enable":
                if (set(fields or {}) != {"confirm", "training_off"} or fields["confirm"] is not True
                        or fields["training_off"] is not True or data.get("terra") or data["mode"] != "live"
                        or not data["connected"] or data["paused"] or data["error"]):
                    raise MailError("invalid")
                try:
                    binding = self.reviewer.driver.binding()
                except Exception:
                    raise MailError("terra") from None
                hourly.enable(data, binding, self.clock())
            elif action == "terra_prepare":
                response = self.reviewer.prepare(self, data, ref)
            elif action in drafts.FIELDS:
                mid, row = self._resolve(data, ref)
                simulated = data["mode"] == "demo"
                if simulated:
                    drafts.retain_notes(self.notebook.practice, demo.rows(data["demo_at"]), now)
                response = self.notebook.apply(action, fields or {}, data, mid, row,
                                               demo.ADDRESS if simulated else account(self.root), now)
                if not simulated and action == "unpair" and family.member(data, row):
                    data.pop("family", None)
                if "revision" in response:
                    response["signature"] = ("Samantha · AI asistentka rodiny" if simulated
                                             else delivery.signature(self.root))
            else:
                response = self._apply(data, action, ref, scheduled)
            if action in {"disable","disconnect","clear","strict","terra_disable","owners_on","owners_off",
                          "receipts_off","writer_off","pause","connect_writer"}:
                data.pop("documents",None)
            if action in {"disable","disconnect","clear","strict","terra_disable","owners_on","owners_off",
                          "family_on","family_off","receipts_off","writer_off","unpair","pause","pictures_off",
                          "connect_writer"}:
                data.pop("pictures", None)
                data["picture_epoch"] = secrets.token_hex(16)
                self.pictures.cache.clear()
        except Exception as exc:
            error = exc if isinstance(exc, MailError) else MailError("protocol")
            code = error.code
            data = old
            if action == "disconnect":
                data["paused"] = True
                for name in AUTOMATIONS:
                    data.pop(name, None)
            if action in {"refresh","more","terra_prepare"} and code not in {"invalid","busy"}:
                for name in AUTOMATIONS:
                    if data.get(name):
                        data[name]["interrupted"] = True
            if action in {"connect_writer","auto_reply"}:
                data["writer_error"] = code
            elif (action not in INTERACTIVE and old["mode"] == "live"
                    and code not in {"invalid", "expired", "cancelled", "busy", "limit"}):
                data.update(error=code, due=self.clock() + 300,
                            retry=max(data["retry"], self.clock() + error.retry_after))
                if code in BLOCKED:
                    self.api = None
            if action not in INTERACTIVE and action not in {"connect_writer","auto_reply"}:
                self.failure = code
        now = self.clock()
        data["audit"].append(dict(utc=int(now), event=action, id=secrets.token_hex(8),
                                  status="error" if code else "ok", code=code))
        retain(data, now)
        atomic_write_json(self.path, data)
        if not code and action in {"refresh", "more"}:
            self.hold_until = 0
        self.next_check = 0
        if code and action in INTERACTIVE:
            raise MailError(code)
        return response

    def _apply(self, data, action, ref, scheduled):
        now, mode = self.clock(), data["mode"]
        if action == "disable":
            hourly.disable(data)
            self.api = None
            self.notebook.reset_demo()
            data.update(mode="disabled", paused=True, generation=secrets.token_hex(8))
        elif action in {"live", "demo"} and mode == "disabled":
            if action == "live":
                data["owner"] = digest(account(self.root))
            data.update(mode=action, demo_at=int(now), generation=secrets.token_hex(8))
        elif action == "refresh" and mode == "demo":
            data.update(demo_at=int(now))
        elif action == "open" and mode != "disabled":
            mid, row = self._resolve(data, ref)
            detail = self._open(data, mid, row)
            if mode == "live" and data.get("terra") and "notice" not in detail:
                detail.update(self.reviewer.detail(data, mid, account(self.root)))
            if mode == "live" and mid in data["rows"] and self._ref(data, mid) != ref:
                # The first open can upgrade a pre-P2 metadata row.
                detail["current_ref"] = self._ref(data, mid)
            return detail
        elif mode != "live":
            raise MailError("invalid")
        elif action == "disconnect":
            self.api = None
            self._forget_writer(data)
            self.vault(account(self.root)).forget()
            hourly.disable(data)
            data.update(empty(), audit=data["audit"], mode="live", owner=data["owner"])
        elif action == "clear":
            hourly.disable(data)
            data.update(rows={}, page="", cursor="", last=0, paused=True, generation=secrets.token_hex(8))
        elif action == "terra_disable":
            hourly.disable(data)
        elif action in {"strict", "content"}:
            if action == "strict":
                hourly.disable(data)
            data.update(strict=action == "strict")
        elif action in {"pause", "resume"} and data["connected"]:
            data.update(paused=action == "pause", due=now)
            for name in AUTOMATIONS:
                if data.get(name):
                    data[name].update(since=now, generation=secrets.token_hex(16))
            if action == "pause":
                self.api = None
        elif action == "connect_writer":
            if not data["connected"] or data["paused"] or data["error"] or data["strict"]:
                raise MailError("invalid")
            candidate = self.outbox.factory(self.root, account(self.root), self.stop)
            candidate.connect()
            data.update(outgoing=True, writer_error="")
        elif action == "connect":
            if data["connected"] and data["error"] not in BLOCKED:
                raise MailError("invalid")
            candidate = self.provider(self.root, account(self.root), self.stop)
            candidate.connect()
            self.api = candidate
            data.update(connected=True, paused=False, error="", due=now + 300, retry=0)
        elif action in {"refresh", "more"} and data["connected"]:
            if (data["paused"] or (data["error"] in BLOCKED and data["error"] != "keychain")
                    or (action == "more" and not data["page"]) or now < data["retry"]
                    or (scheduled and now < data["due"] and not hourly.due(data, now))):
                raise MailError("invalid")
            api = self._ready()
            data.update(synchronize(api, data, self.clock(), more=action == "more"))
            if self.stop.is_set():
                raise MailError("cancelled")
            for name in AUTOMATIONS:
                group = data.get(name)
                if group and (group.pop("interrupted", False) or (data["last"] and now - data["last"] > 900)):
                    # Resume assessment, never send a batch of delayed replies after an outage.
                    group.update(since=now, generation=secrets.token_hex(16))
            data.update(last=int(self.clock()), due=self.clock() + 300, error="", retry=0)
            hourly.checked(data, now)
        else:
            raise MailError("invalid")
        return {}

    def _forget_writer(self, data):
        if data.get("outgoing"):
            self.outbox.factory(self.root, account(self.root), self.stop).vault.forget()
        for name in AUTOMATIONS:
            data.pop(name, None)
        data.update(outgoing=False, writer_error="")

    def _ready(self):
        if not self.api:
            self.api = self.provider(self.root, account(self.root), self.stop)
        self.api.ready()
        return self.api

    def _resolve(self, data, ref):
        if data["mode"] not in {"demo", "live"}:
            raise MailError("expired")
        simulated = data["mode"] == "demo"
        rows = demo.rows(data["demo_at"]) if simulated else data["rows"]
        mid = next((key for key in rows if self._ref(data, key) == ref), None)
        if mid is None:
            raise MailError("expired")
        return mid, rows[mid]

    def _open(self, data, mid, row, *, reviewing=False):
        simulated = data["mode"] == "demo"
        if not simulated:
            if ((data["strict"] and "thread" in row) or data["paused"] or data["error"] in BLOCKED
                    or self.clock() < data["retry"] or not data["connected"]):
                return {"notice": "metadata"}
            api = self._ready()
            mailbox = account(self.root) if ((reviewing and data.get("receipts"))
                                              or data.get("notes", {}).get("owner_pins")) else None
            row = current(api, mid, receipt_mailbox=mailbox)
            if not row:
                data["rows"].pop(mid)
                return {"notice": "missing"}
            data["rows"][mid] = dict(row, new=data["rows"][mid].get("new", False))
            if data["strict"] or (reviewing and not hourly.eligible(data, mid)):
                return {"notice": "metadata"}
        if row["size"] <= 0 or (simulated and row["size"] > MAX_PREVIEW_JSON):
            return {"notice": "large"}
        if simulated:
            return preview(demo.example(int(mid), data["demo_at"])["payload"])
        try:
            message = api.message(mid, full=True)
        except MailError as error:
            if error.code == "limit":
                return {"notice": "large"}
            if error.code != "missing":
                raise
            message = None
        if not message or message["id"] != mid or not in_inbox(message):
            data["rows"].pop(mid)
            return {"notice": "missing"}
        return preview(message["payload"], include_size=reviewing)
