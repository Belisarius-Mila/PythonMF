"""One local mailbox, single-flight refresh and explicitly authorized review."""
import hmac
import secrets
import threading
import time

from app.file_persistence import FileLockTimeoutError, atomic_write_json, exclusive_file_lock
from . import demo, drafts, hourly, MailError, MAX_SIZE, ROOT
from .gmail import Gmail
from .local import Keychain, account, digest, private_directory, read_private
from .message import clean, in_inbox, preview
from .sync import current, retain, synchronize

BLOCKED = {"account", "scope", "consent", "state", "reauth", "keychain", "client", "private"}
JOBS = {"connect", "refresh", "more"}
ACTIONS = JOBS | set(drafts.FIELDS) | {"demo", "live", "disable", "pause", "resume", "disconnect", "clear",
                  "strict", "content", "open", "terra_enable", "terra_disable"}


def empty():
    return dict(mode="disabled", connected=False, paused=True, strict=True, error="", rows={},
                last=0, due=0, retry=0, audit=[], page="", cursor="", notes={})


def background(target):
    threading.Thread(target=target, name="samantha-mail", daemon=True).start()


class MailService:
    def __init__(self, root=ROOT, *, clock=time.time, start=background, provider=Gmail, vault=Keychain,
                 draft_vault=drafts.DraftKeychain, reviewer=None):
        self.root, self.clock, self.start = root, clock, start
        self.path = root / "index.json"
        self.provider, self.vault = provider, vault
        self.notebook = drafts.Notebook(draft_vault)
        self.reviewer = reviewer or hourly.Hourly()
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
            if state := data.get("terra"):
                result["terra"] = dict(checked=state["checked"], next=hourly.next_hour(state),
                                       error=state["error"], reading=bool(self.reviewer.current))
            result.update(mailbox=account(self.root), connected=data["connected"], paused=data["paused"],
                          strict=data["strict"], last=data["last"], more=bool(data["page"]),
                          error=self.failure or data["error"], blocked=data["error"] in BLOCKED,
                          retry=data["retry"] if data["retry"] > self.clock() else 0)
        result["rows"] = [dict(drafts.decorate(row, notes, mid, result["mailbox"]),
                               review=self.reviewer.status(data, mid) if mode == "live" else "",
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
            if (data["mode"] == "live" and data["connected"] and not data["paused"]
                    and data["error"] not in BLOCKED and now >= data["retry"]):
                if now >= self.hold_until and (now >= data["due"] or hourly.due(data, now)):
                    self.command("refresh", scheduled=True)
                else:
                    self.reviewer.schedule(self, data)
        except Exception:
            self.failure = "storage"

    def command(self, action, ref="", *, scheduled=False, fields=None):
        if action not in ACTIONS and not (scheduled and action == "terra_prepare"):
            raise MailError("invalid")
        if action in {"disable", "disconnect", "pause", "clear", "strict", "terra_disable"} and self.busy:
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
        interactive = action in drafts.FIELDS or action in {"terra_enable", "terra_disable"}
        try:
            if action in JOBS:
                # Even a failed atomic write must not trigger a fast retry loop.
                self.hold_until = self.clock() + 300
            private_directory(self.root)
            with exclusive_file_lock(self.root / "transaction", timeout=0):
                return self._transaction(action, ref, scheduled, fields)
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
            if action == "terra_enable":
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
                if "revision" in response:
                    profile = {} if simulated else read_private(self.root / "account.json")
                    signature = profile.get("signature")
                    response["signature"] = (clean(signature, 120) if isinstance(signature, str) else "") or (
                        "Samantha · AI asistentka rodiny")
            else:
                response = self._apply(data, action, ref, scheduled)
        except Exception as exc:
            error = exc if isinstance(exc, MailError) else MailError("protocol")
            code = error.code
            data = old
            if action == "disconnect":
                data["paused"] = True
            if (action not in drafts.FIELDS and action != "terra_enable" and old["mode"] == "live"
                    and code not in {"invalid", "expired", "cancelled", "busy", "limit"}):
                data.update(error=code, due=self.clock() + 300,
                            retry=max(data["retry"], self.clock() + error.retry_after))
                if code in BLOCKED:
                    self.api = None
            if action not in drafts.FIELDS:
                self.failure = code
        now = self.clock()
        data["audit"].append(dict(utc=int(now), event=action, id=secrets.token_hex(8),
                                  status="error" if code else "ok", code=code))
        retain(data, now)
        atomic_write_json(self.path, data)
        if not code and action in {"refresh", "more"}:
            self.hold_until = 0
        self.next_check = 0
        if code and (action in drafts.FIELDS or action == "terra_enable"):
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
            if action == "pause":
                self.api = None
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
            data.update(last=int(self.clock()), due=self.clock() + 300, error="", retry=0)
            hourly.checked(data, now)
        else:
            raise MailError("invalid")
        return {}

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
            row = current(api, mid)
            if not row:
                data["rows"].pop(mid)
                return {"notice": "missing"}
            data["rows"][mid] = dict(row, new=data["rows"][mid].get("new", False))
            if data["strict"] or (reviewing and not hourly.eligible(data, mid)):
                return {"notice": "metadata"}
        if not 0 < row["size"] <= MAX_SIZE:
            return {"notice": "large"}
        if simulated:
            return preview(demo.example(int(mid), data["demo_at"])["payload"])
        try:
            message = api.message(mid, full=True)
        except MailError as error:
            if error.code != "missing":
                raise
            message = None
        if not message or message["id"] != mid or not in_inbox(message):
            data["rows"].pop(mid)
            return {"notice": "missing"}
        return preview(message["payload"])
