"""Five-minute Gmail snapshots, one durable claim per message, encrypted advice only."""
import base64
import json
import secrets
import threading
from datetime import datetime

from app.file_persistence import atomic_write_json, exclusive_file_lock
from . import alerts, drafts, family, receipts, MailError
from .local import Keychain, account, digest
from .terra import Terra

HOUR = 3600  # Rolling picture limit, independent of the mailbox schedule.
CHECK_INTERVAL = 5 * 60
MAX_RECORDS = 1000  # Bound the replay ledger within the private index size limit.


class ReviewKeychain(Keychain):
    service = "cz.samantha.mail.terra.v1"


def enable(data, binding, now):
    data["terra"] = dict(binding=binding, consent=secrets.token_hex(16), since=now, checked=0,
                         restore_strict=data["strict"], entries={}, error="")
    data["strict"] = False


def disable(data):
    data.pop("documents", None)
    data.pop("pictures", None)
    data.pop("family", None)
    data.pop("receipts", None)
    state = data.pop("terra", {})
    if state.get("restore_strict"):
        data["strict"] = True


def next_check(state):
    return (int(max(state["since"], state["checked"])) // CHECK_INTERVAL + 1) * CHECK_INTERVAL


def active(data):
    return (data["mode"] == "live" and data["connected"] and not data["paused"]
            and not data["strict"] and not data["error"] and bool(data.get("terra")))


def due(data, now):
    return active(data) and now >= next_check(data["terra"])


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
            # Forget the advice, but keep an open task visible for the life of the inbox row.
            entries[key] = {"utc": entry["utc"], "state": "expired",
                            "task": bool(entry.get("task") and not entry.get("closed")
                                         and data["rows"].get(entry["mid"], {}).get("thread") == entry["thread"])}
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
    cutoff = state["checked"] // CHECK_INTERVAL * CHECK_INTERVAL
    return (row and max(state["since"], state.get("floor", 0)) < row["utc"] < cutoff
            and digest(mid) not in state["entries"] and not state["error"])


def allowed(data, mid, mailbox):
    row = data["rows"][mid]
    return bool(row["thread"] and drafts.decorate(row, data.get("notes", {}), mid, mailbox)["paired"])


def binding(data, mid):
    row = data["rows"][mid]
    return (data.get("family", {}).get("generation"), data.get("receipts", {}).get("generation"),
            tuple(data.get("notes", {}).get("owner_pins", ())),
            data.get("pictures", {}).get("generation"),
            row["thread"], row["sender"], row["reply"], row["subject"], row["utc"])


def aad(data, mid, entry):
    return json.dumps(["sami-review-v1", data["owner"], data["terra"]["consent"], mid,
                       entry["thread"], entry["until"]]).encode()


class Hourly:
    def __init__(self, driver=None, vault=ReviewKeychain, notifier=alerts.notify_owner):
        self.driver = driver or Terra()
        self.vault = vault
        self.flight = threading.Lock()
        self.current = None
        self.notify = notifier

    def flags(self, data, mid, record, receipt):
        entry = data.get("terra", {}).get("entries", {}).get(digest(mid), {})
        return dict(review=self.status(data, mid), **alerts.flags(entry, record, receipt, reviewing=self.current == mid))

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
        mailbox = account(mail.root)
        owner = family.owner(data, row) and row["pairable"] and bool(row.get("verified_direct"))
        candidate = row.pop("direct", False) and receipts.permits(data, mid, row, mailbox, mail.clock())
        if detail.get("notice") or not detail.get("text", "").strip():
            if not candidate or not row["subject"] or detail.get("notice") not in (None, "large"):
                data["terra"]["entries"][digest(mid)] = dict(state="skipped", utc=row["utc"])
                return {}
            # Only the subject can be assessed. Never request an attachment or allow a draft.
            detail = dict(text="", files=[], truncated=True)
        relative = family.member(data, row)
        authenticated = False
        if relative and not detail["truncated"] and family.permits(data, mid, row, mailbox, mail.clock()):
            try:
                writer = mail.outbox.ready(mail, data)
                mail.outbox.source(mail, data, mid, writer, auto=True)
                authenticated = True
            except Exception:
                # The read-only flow stays available without a working write grant.
                authenticated = False
        files = bool(row["possible_files"] or detail["files"])
        source = dict(subject=row["subject"], date=datetime.fromtimestamp(row["utc"], drafts.PRAGUE).isoformat(),
                      text=detail["text"], truncated=detail["truncated"], family=authenticated,
                      allow_proposal=allowed(data, mid, mailbox) and not detail["truncated"] and not files)
        if owner:
            source["owner"] = True
        from . import documents
        work = documents.offer(mail,data,row,source,files) if candidate and owner else None
        issue = ""
        if work:  # offer has already verified the approval and its byte limit.
            limit = data["documents"].get("max_bytes", documents.PREVIOUS_LIMIT)
            issue = documents.size_problem(detail.get("attachment_size"), limit)
        link = documents.link_question(mail,data,mid,source) if work and not detail["files"] else None
        return dict(source=source, thread=row["thread"], mailbox=mailbox, binding=data["terra"]["binding"],
                    documents=work, link=link, size_problem=issue,
                    relative=relative, files=files, has_attachment=bool(detail["files"]),
                    authority=binding(data, mid), candidate=candidate,
                    create=not any("box" in e for e in data["terra"]["entries"].values()))

    def reply(self, mail, data, mid, fields):
        """Only the live review can initiate an automatic reply. Never drain a backlog of proposals."""
        state = data.get("terra", {})
        entry = state.get("entries", {}).get(digest(mid), {})
        if (not active(data) or mid not in data["rows"] or state.get("consent") != fields["consent"]
                or binding(data, mid) != fields["authority"]
                or not entry.get("automatic") or entry.get("closed")):
            return
        value = self.detail(data, mid, account(mail.root)).get("assessment", {})
        receipt = receipts.kind(value) if entry.get("acknowledge") else ""
        if entry.get("acknowledge") and not receipt:
            return
        if receipt in receipts.QUESTIONS:
            from . import documents
            cfg = data.get("documents", {})
            if (not cfg or cfg["generation"] != fields.get("documents") or data.get("writer_error")
                    or not family.owner(data, data["rows"][mid])):
                return
            documents.approved_limit(data, mail.root)
        text = ""
        if entry.get("answer"):
            if value.get("handling") != "routine" or value.get("decision") != "reply" or not value.get("proposal"):
                return
            text = value["proposal"]
        mail.outbox.automatic(mail, data, mid, text, receipt=receipt)
        if text or not family.member(data, data["rows"][mid]):
            entry.pop("manual", None)

    def _run(self, mail, mid, consent):
        from . import documents
        key = digest(mid)
        claimed = False
        automatic = alert = False
        work_mode = None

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
                    # No model request. Preserve the message for the next scheduled check.
                    state["error"] = "unavailable"
                elif (result and active(data) and entry.get("state") == "unknown"
                      and data["rows"].get(mid, {}).get("thread") == job["thread"]):
                    if job["source"].get("clarification_only") and receipts.kind(result) != "clarify":
                        # Even an inconsistent reviewer must never promise or start quoted work.
                        result.update(decision="review", receipt="skip", deliverable="none",
                                      image_brief="", proposal="")
                    if not allowed(data, mid, job["mailbox"]):
                        result["proposal"] = ""
                    unchanged = job["authority"] == binding(data, mid)
                    same_family = job["source"]["family"] and unchanged
                    receipt = receipts.kind(result) if job["candidate"] and unchanged else ""
                    authorized = bool(job.get("documents") and unchanged and job["candidate"]
                                      and job["source"].get("owner") and not job["relative"]
                                      and data.get("documents",{}).get("generation")==job["documents"])
                    if (authorized and job.get("size_problem") and receipt=="solution"
                            and result.get("handling")=="routine" and result.get("decision")=="reply"
                            and result.get("deliverable") in documents.MODES):
                        issue = job["size_problem"]
                        result.update(kind="request", receipt="message", deliverable="clarify", size_problem=issue,
                                      reason=receipts.SIZE_PROBLEMS[issue], proposal="", image_brief="")
                        entry["work_status"] = issue
                        receipt = receipts.kind(result)
                    elif (authorized and not job["has_attachment"] and not job.get("link") and receipt=="solution"
                            and result.get("handling")=="routine" and result.get("decision")=="reply"
                            and result.get("deliverable") in ("edit_document","format_document","clean_pdf")):
                        # The model names the requested work. Only the MIME data proves a file exists.
                        result.update(kind="request", receipt="message", deliverable="clarify",
                                      missing_file=True, proposal="", image_brief="",
                                      reason="Zadání je jasné, v této zprávě chybí soubor k úpravě.")
                        receipt = receipts.kind(result)
                    if receipt in receipts.QUESTIONS and not (authorized and job["source"].get("clarification_allowed")):
                        receipt = ""
                    requested = result.get("deliverable", "none") != "none"
                    answer = (same_family and not requested and not job["files"] and bool(result.get("proposal"))
                              and result.get("handling") == "routine" and result["decision"] == "reply"
                              and result.get("receipt") != "skip"
                              and (not data.get("receipts") or receipt == "message"))
                    automatic = bool((answer or receipt) and not data.get("notes", {}).get("drafts", {}).get(mid))
                    entry.update(alerts.classify(result, job["relative"]))
                    # The work survives even when no acknowledgement can be sent.
                    entry["task"] = bool(requested or (entry["task"] and same_family)
                                         or receipts.kind(result) in receipts.TASKS
                                         or (result.get("kind") == "request" and result["decision"] == "reply"
                                             and result.get("receipt") == "message" and not answer))
                    entry["image"] = result.get("deliverable") == "image"
                    if (authorized and job["source"].get("work") and receipt=="solution" and automatic
                            and result.get("handling")=="routine"):
                        work_mode = documents.MODES.get(result.get("deliverable"))
                        if work_mode:
                            if work_mode == "read":
                                job["link"] = None
                            job["repeat"] = result.get("repeat") is True
                            entry["work_status"] = "waiting"
                    entry["safe_image"] = bool(entry["image"] and unchanged and job["candidate"]
                        and not job["files"] and not job["source"]["truncated"]
                        and result.get("handling") in {"routine","chatgpt"}
                        and (same_family or job["source"].get("owner")))
                    alert = entry["attention"]
                    entry.update(automatic=automatic, acknowledge=bool(receipt), answer=answer,
                                 manual=(job["relative"] or bool(receipt)) and not entry["task"])
                    entry.update(state="ready", mid=mid, thread=job["thread"], until=int(mail.clock()) + drafts.TTL)
                    nonce = secrets.token_bytes(12)
                    raw = json.dumps(result, ensure_ascii=False).encode()
                    box = cipher.encrypt(nonce, raw, aad(data, mid, entry))
                    entry["box"] = base64.b64encode(nonce + box).decode()
                atomic_write_json(mail.path, data)
            if alert:
                with exclusive_file_lock(mail.root / "transaction"):
                    data = mail._load()
                    state = data.get("terra", {})
                    entry = state.get("entries", {}).get(key, {})
                    if (state.get("consent") == consent and active(data) and entry.get("attention")
                            and not entry.get("closed") and not self.notify()):
                        entry["notification_failed"] = True
                        atomic_write_json(mail.path, data)
            if automatic:
                mail.command("auto_reply", mid, scheduled=True,
                             fields={"consent":consent, "authority":job["authority"], "documents":job["documents"]})
                if entry.get("safe_image"):
                    mail.pictures.after_receipt(mail, mid, consent, job["authority"])
                elif work_mode:
                    documents.run(mail,mid,job,work_mode)
        except MailError as error:
            if error.code != "busy":
                mail.failure = error.code
        except Exception:
            mail.failure = "storage"
        finally:
            self.current = None
            self.flight.release()
            mail.next_check = 0
