"""Hourly Gmail snapshots, one durable claim per message, encrypted advice only."""
import base64
import json
import secrets
import threading
from datetime import datetime

from app.file_persistence import atomic_write_json, exclusive_file_lock
from . import drafts, MailError
from .local import Keychain, account, digest
from .terra import Terra

HOUR = 3600
MAX_RECORDS = 1000  # Bound the replay ledger within the private index size limit.


class ReviewKeychain(Keychain):
    service = "cz.samantha.mail.terra.v1"


def enable(data, binding, now):
    data["terra"] = dict(binding=binding, consent=secrets.token_hex(16), since=now, checked=0,
                         restore_strict=data["strict"], entries={}, error="")
    data["strict"] = False


def disable(data):
    state = data.pop("terra", {})
    if state.get("restore_strict"):
        data["strict"] = True


def next_hour(state):
    return (int(max(state["since"], state["checked"])) // HOUR + 1) * HOUR


def active(data):
    return (data["mode"] == "live" and data["connected"] and not data["paused"]
            and not data["strict"] and not data["error"] and bool(data.get("terra")))


def due(data, now):
    return active(data) and now >= next_hour(data["terra"])


def checked(data, now):
    if due(data, now):
        data["terra"].update(checked=int(now), error="")


def retain(data, now):
    state = data.get("terra", {})
    entries = state.get("entries", {})
    changed = False
    for key, entry in list(entries.items()):
        if entry["utc"] <= now - 30 * 86400:
            del entries[key]
            changed = True
        elif "box" in entry and (entry["until"] <= now or
                data["rows"].get(entry["mid"], {}).get("thread") != entry["thread"]):
            # Keep only a short-lived fingerprint, even after archival and re-entry.
            entries[key] = {"utc": entry["utc"], "state": "expired"}
            changed = True
    if len(entries) > MAX_RECORDS:
        # Forget only fingerprints for absent messages. Advance the time floor so
        # restoring a very old message cannot resubmit a previously claimed turn.
        present = {digest(mid) for mid in data["rows"]}
        absent = sorted((e["utc"], k) for k, e in entries.items() if k not in present)
        for utc, key in absent[:len(entries) - MAX_RECORDS]:
            state["floor"] = max(state.get("floor", 0), utc)
            del entries[key]
            changed = True
    return changed


def eligible(data, mid):
    state = data["terra"]
    row = data["rows"].get(mid)
    return (row and max(state["since"], state.get("floor", 0)) < row["utc"] < state["checked"] // HOUR * HOUR
            and digest(mid) not in state["entries"] and not state["error"])


def allowed(data, mid, mailbox):
    row = data["rows"][mid]
    return bool(row["thread"] and drafts.decorate(row, data.get("notes", {}), mid, mailbox)["paired"])


def aad(data, mid, entry):
    return json.dumps(["sami-review-v1", data["owner"], data["terra"]["consent"], mid,
                       entry["thread"], entry["until"]]).encode()


class Hourly:
    def __init__(self, driver=None, vault=ReviewKeychain):
        self.driver = driver or Terra()
        self.vault = vault
        self.flight = threading.Lock()
        self.current = None

    def status(self, data, mid):
        entry = data.get("terra", {}).get("entries", {}).get(digest(mid), {})
        if self.current == mid and data.get("terra"):
            return "reading"
        return entry.get("state", "")

    def detail(self, data, mid, mailbox):
        entry = data.get("terra", {}).get("entries", {}).get(digest(mid), {})
        if not entry.get("box") or entry["thread"] != data["rows"][mid]["thread"]:
            return {}
        try:
            sealed = base64.b64decode(entry["box"], validate=True)
            cipher = drafts._cipher(self.vault(mailbox), create=False)
            result = json.loads(cipher.decrypt(sealed[:12], sealed[12:], aad(data, mid, entry)))
            if not allowed(data, mid, mailbox):
                result["proposal"] = ""
            return {"assessment": result}
        except Exception:
            return {"assessment_error": True}

    def schedule(self, mail, data):
        if not active(data):
            return
        mid = next((key for key in reversed(data["rows"]) if eligible(data, key)), None)
        if mid is None or not self.flight.acquire(blocking=False):
            return
        self.current = mid
        try:
            mail.start(lambda: self._run(mail, mid, data["terra"]["consent"]))
        except Exception:
            if self.current is not None:
                self.current = None
                self.flight.release()
            raise

    def prepare(self, mail, data, mid):
        """Under the regular Gmail transaction. Never persist or expose this input."""
        if not active(data) or not eligible(data, mid):
            return {}
        try:
            detail = mail._open(data, mid, data["rows"][mid], reviewing=True)
        except MailError as error:
            if error.code != "limit":
                raise
            detail = {"notice": "large"}
        if mid not in data["rows"] or not eligible(data, mid):
            return {}
        row = data["rows"][mid]
        if detail.get("notice") or not detail.get("text", "").strip():
            data["terra"]["entries"][digest(mid)] = dict(state="skipped", utc=row["utc"])
            return {}
        mailbox = account(mail.root)
        source = dict(subject=row["subject"], date=datetime.fromtimestamp(row["utc"], drafts.PRAGUE).isoformat(),
                      text=detail["text"], truncated=detail["truncated"],
                      allow_proposal=allowed(data, mid, mailbox) and not detail["truncated"])
        return dict(source=source, thread=row["thread"], mailbox=mailbox, binding=data["terra"]["binding"],
                    create=not any("box" in e for e in data["terra"]["entries"].values()))

    def _run(self, mail, mid, consent):
        key = digest(mid)
        claimed = False

        def claim():
            nonlocal claimed
            with exclusive_file_lock(mail.root / "transaction"):
                data = mail._load()
                state = data.get("terra", {})
                if (state.get("consent") != consent or not active(data) or not eligible(data, mid)
                        or data["rows"][mid]["thread"] != job["thread"]
                        or (job["source"]["allow_proposal"] and not allowed(data, mid, job["mailbox"]))):
                    raise MailError("cancelled")
                state["entries"][key] = dict(state="unknown", utc=data["rows"][mid]["utc"])
                retain(data, mail.clock())
                atomic_write_json(mail.path, data)
                claimed = True

        try:
            job = mail.command("terra_prepare", mid, scheduled=True)
            if not job:
                return
            result = None
            try:
                cipher = drafts._cipher(self.vault(job["mailbox"]), create=job["create"])
                result = self.driver.read(job["binding"], job["source"], claim)
            except MailError as error:
                if error.code == "cancelled":
                    return
            except Exception:
                pass  # No exception, prompt or raw provider receipt enters the mail index.
            with exclusive_file_lock(mail.root / "transaction", timeout=40):
                data = mail._load()
                state = data.get("terra", {})
                if state.get("consent") != consent:
                    return
                entry = state["entries"].get(key, {})
                if not claimed:
                    # No model request. Preserve the message for the next hourly check.
                    state["error"] = "unavailable"
                elif (result and active(data) and entry.get("state") == "unknown"
                      and data["rows"].get(mid, {}).get("thread") == job["thread"]):
                    if not allowed(data, mid, job["mailbox"]):
                        result["proposal"] = ""
                    entry.update(state="ready", mid=mid, thread=job["thread"], until=int(mail.clock()) + drafts.TTL)
                    nonce = secrets.token_bytes(12)
                    raw = json.dumps(result, ensure_ascii=False).encode()
                    box = cipher.encrypt(nonce, raw, aad(data, mid, entry))
                    entry["box"] = base64.b64encode(nonce + box).decode()
                atomic_write_json(mail.path, data)
        except MailError as error:
            if error.code != "busy":
                mail.failure = error.code
        except Exception:
            mail.failure = "storage"
        finally:
            self.current = None
            self.flight.release()
            mail.next_check = 0
