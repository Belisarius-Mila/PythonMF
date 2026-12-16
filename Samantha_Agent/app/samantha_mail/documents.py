"""Owner-only document work. A verified clarification may use one prior attachment."""
import base64
import hashlib
import json
import re
import secrets
from email import policy
from email.parser import BytesParser

from app.file_persistence import atomic_write_json, exclusive_file_lock
from . import delivery, document_task, family, hourly, office, receipts, scan_pdf, MailError
from .local import account, digest
from .message import headers, in_inbox, preview

FIELDS = {"documents_preview":set(), "documents_on":{"fingerprint","confirm","training_off"},
          "documents_off":set()}
MODES = {"edit_document":"edit", "draft_reply":"read", "format_document":"design", "clean_pdf":"scan"}
PREVIOUS_LIMIT = 900_000
# Split the common Czech and English inline forward markers before model assessment.
BOUNDARY = re.compile(
    r"(?im)^[ \t]*(?:[-–—_ ]*(?:(?:začátek )?přepos(?:í)?lané zprávy|"
    r"přepos(?:í)?lan[áý] (?:zpráva|e-?mail)|původní (?:zpráva|e-?mail)|begin forwarded message|"
    r"forwarded message|original message)|(?:from|od|odesílatel|odesláno)\s*:|>)")
PROBLEMS = {
    "input":"Podklad se mi nepodařilo bezpečně přečíst. Pošli prosím jedinou jednoduchou přílohu "
            "DOCX, XLSX, TXT nebo PDF bez maker, hesla a externích odkazů.",
    **receipts.SIZE_PROBLEMS,
    "scan":"Nepodařilo se mi bezpečně vyčistit a ověřit sken. Pošli prosím samotné PDF "
           "do 20 stran bez hesla, formulářů a digitálního podpisu.",
    "worker":"Zadání jsem přečetla, ale od ChatGPT jsem nezískala použitelný výsledek.",
    "response":"Připravené shrnutí nebo návrh odpovědi neprošly kontrolou. Výsledek proto neposílám.",
    "copy":"Podklad jsem přečetla, ale z navržených změn se mi nepodařilo vytvořit a ověřit kopii souboru.",
    "facts":"Při kontrole jsem nedokázala ověřit, že návrh zachovává původní fakta. Výsledek proto neposílám.",
    "layout":"Při kontrole jsem našla problém v členění upraveného dokumentu. Kopii proto neposílám.",
    "incomplete":"Připravený návrh nesplnil celé zadání. Neúplný výsledek proto neposílám.",
    "safety":"Návrh neprošel bezpečnostní kontrolou. Výsledek proto neposílám.",
    "review":"Návrh vznikl, ale závěrečná kontrola nepotvrdila jeho správnost. Výsledek proto neposílám.",
    "service":"Zpracování se přerušilo. Ověř prosím stav úkolu v Poště Samanthy.",
}


def setup(data, root, *, limit=office.MAX_BYTES):
    owners = family.owner_preview(root)["addresses"]
    if (not owners or sorted(digest(v) for v in owners) != sorted(data.get("notes",{}).get("owner_pins",()))
            or not data.get("terra") or not data.get("receipts") or not data.get("outgoing")):
        raise MailError("pairing")
    scope = ["owner-documents-v1",data["owner"],owners,data["terra"]["consent"],limit,
             sorted(office.TYPES)]
    return dict(addresses=owners, fingerprint=digest(json.dumps(scope)))


def needs_upgrade(data):
    return bool(data.get("documents") and "max_bytes" not in data["documents"])


def approved_limit(data, root):
    # Old consents pin 900 kB. Never turn a changed setting into consent.
    cfg = data["documents"]
    limit = cfg.get("max_bytes", PREVIOUS_LIMIT)
    if limit not in (PREVIOUS_LIMIT, office.MAX_BYTES) or cfg["fingerprint"] != setup(data, root, limit=limit)["fingerprint"]:
        raise MailError("pairing")
    return limit


def enable(mail, data, fields):
    if (fields["training_off"] is not True or fields["confirm"] is not True
            or not hourly.active(data) or (data.get("documents") and not needs_upgrade(data)) or data.get("writer_error")
            or setup(data,mail.root)["fingerprint"] != fields["fingerprint"]):
        raise MailError("invalid")
    if needs_upgrade(data):
        approved_limit(data, mail.root)
    data["documents"] = dict(fingerprint=fields["fingerprint"], since=mail.clock(),
                             generation=secrets.token_hex(16), max_bytes=office.MAX_BYTES)


def split(text):
    boundary = BOUNDARY.search(text)
    if boundary:
        return text[:boundary.start()].strip(), text[boundary.start():].strip()
    return text.strip(), ""


def _previous_request(mail, data, row, quoted):
    """Only recognize an exact quote of this owner's own unsuccessful task.

    Compare locally. No text from an earlier message is added to the model input.
    """
    lines = [line.strip() for line in quoted.splitlines() if line.strip()]
    if not lines or not all(line.startswith(">") for line in lines):
        return ""
    unquoted = "\n".join(line[1:].strip() for line in lines).strip()
    if not unquoted or split(unquoted)[1]:
        return ""
    out = mail.outbox
    records = out.records(mail)
    candidates = []
    for mid, prior in data["rows"].items():
        if (not row["thread"] or prior.get("thread") != row["thread"]
                or not data["documents"]["since"] < prior["utc"] < row["utc"]
                or prior["sender"].lower() != row["sender"].lower()):
            continue
        entry = data["terra"]["entries"].get(digest(mid), {})
        record = records.get(out.key(data,mid), {})
        if (entry.get("task") and not entry.get("closed") and entry.get("thread")==row["thread"]
                and record.get("state")=="accepted" and record.get("work_problem") in PROBLEMS
                and record.get("thread")==digest(row["thread"])):
            candidates.append(mid)
    if len(candidates) != 1:
        return ""
    mid, = candidates
    from .sync import current
    try:
        api = mail._ready()
        prior = current(api,mid,receipt_mailbox=account(mail.root))
        if (not prior or not prior["verified_direct"] or not prior["pairable"]
                or prior["thread"]!=row["thread"] or prior["sender"].lower()!=row["sender"].lower()
                or prior["size"] <= 0):
            return ""
        msg = api.message(mid,full=True)
        if msg.get("id")!=mid or not in_inbox(msg):
            return ""
        original = preview(msg["payload"])
        if (original["truncated"] or split(original["text"])[1]
                or unquoted.split()!=original["text"].split()):
            return ""
        return unquoted
    except (MailError, ValueError, KeyError, TypeError):
        return ""


def offer(mail, data, row, source, files):
    cfg = data.get("documents")
    if (not cfg or not source.get("owner") or source["truncated"] or not cfg["since"] < row["utc"]
            or not data.get("receipts") or not data.get("outgoing") or data.get("writer_error")):
        return None
    try:
        approved_limit(data,mail.root)
    except MailError:
        return None
    request, quoted = split(source["text"])
    if not request and not quoted:
        return None
    source["clarification_allowed"] = True
    if not request:
        # A forward is not authority to act on the quoted text. Only a fixed
        # question to its verified sender is possible, without opening files.
        source.update(clarification_only=True, has_files=bool(files), allow_proposal=False)
        return cfg["generation"]
    if not (files or quoted):
        return cfg["generation"]
    if not quoted and re.match(r"(?i)^(?:fw|fwd|přep|přeposláno)\s*:",row["subject"]):
        return cfg["generation"]
    work = dict(request=request, files=files, forwarded=bool(quoted))
    if files and quoted:
        previous = _previous_request(mail, data, row, quoted)
        if previous:
            work["verified_repeat"] = previous
    source["work"] = work
    return cfg["generation"]


def _one_part(part):
    leaves = []
    stack = [(part,0)]
    visited = 0
    while stack:
        item,depth = stack.pop()
        visited += 1
        office.require(visited<=64 and depth<=10)
        kind = item.get("mimeType","").lower()
        body = item.get("body",{})
        disposition = " ".join(headers(item,"Content-Disposition")).lower()
        if item.get("filename") or "attachment" in disposition or body.get("attachmentId"):
            leaves.append(item)
        elif kind in ("multipart/mixed","multipart/alternative","multipart/related"):
            office.require(len(item["parts"])+visited+len(stack)<=64)
            stack.extend((child,depth+1) for child in item["parts"])
        elif kind not in ("text/plain","text/html"):
            raise ValueError
    if not leaves:
        return None
    leaf, = leaves
    return leaf


def _payload(writer, mid, original=None):
    msg = writer.message(mid, full=True)
    if msg.get("id") != mid or not in_inbox(msg):
        raise MailError("changed")
    payload = msg["payload"]
    detail = preview(payload)
    if detail.get("truncated") or (original is not None and detail["text"] != original):
        raise MailError("changed")
    return payload


def size_problem(size, limit):
    if type(size) is int and size > limit:
        return "size" if size > office.MAX_BYTES else "upgrade"
    return ""


def _file_type(leaf, limit):
    name = leaf.get("filename","")
    office.require(re.fullmatch(r"[^/\\\x00-\x1f]{1,180}\.(docx|xlsx|pdf|txt)",name,re.I))
    ext = name.rsplit(".",1)[-1].lower()
    office.require(leaf.get("mimeType","").lower() in {office.TYPES[ext],"application/octet-stream"})
    body = leaf["body"]
    size = body["size"]
    office.require(type(size) is int and size > 0)
    if problem := size_problem(size, limit):
        raise document_task.DocumentFailure(problem)
    return ext


def _read_file(writer, mid, leaf, *, limit, scan):
    ext = _file_type(leaf, limit)
    if scan and ext != "pdf":
        raise document_task.DocumentFailure("scan")
    body = leaf["body"]
    size = body["size"]
    if "attachmentId" in body:
        office.require(not body.get("data"))
        body = writer.attachment(mid, body["attachmentId"])
        office.require(body.get("size")==size)
    encoded = body["data"]
    office.require(isinstance(encoded,str) and len(encoded)<=4*((size+2)//3))
    raw = base64.b64decode(encoded + "="*(-len(encoded)%4), altchars=b"-_", validate=True)
    office.require(len(raw)==size)
    return (raw if scan else office.Document(ext, raw)), hashlib.sha256(raw).hexdigest()


def read_input(writer, mid, original, *, limit, scan):
    leaf = _one_part(_payload(writer, mid, original))
    return _read_file(writer, mid, leaf, limit=limit, scan=scan) if leaf else (None, "")


def _open_question(data, original, row):
    prior = data["rows"].get(original)
    entry = data["terra"]["entries"].get(digest(original), {})
    return bool(prior and prior["thread"] == row["thread"] and prior["sender"].lower() == row["sender"].lower()
                and data["documents"]["since"] < prior["utc"] < row["utc"]
                and entry.get("state") == "ready" and entry.get("task") and not entry.get("closed")
                and entry.get("thread") == row["thread"] and entry.get("automatic")
                and not entry.get("work_token") and not data.get("notes",{}).get("drafts",{}).get(original))


def _linked_file(mail, data, mid, writer, text, *, acknowledged):
    """Prove original -> our exact question -> direct reply, never search by subject."""
    from .sync import current
    row = data["rows"][mid]
    out = mail.outbox
    ledger = out.records(mail)
    thread = writer.thread(row["thread"])
    size = 4 if acknowledged else 3
    tail = [x["id"] for x in thread["messages"][-size:]]
    if thread["id"] != row["thread"] or len(tail) != size or tail[2] != mid or len(set(tail)) != size:
        raise MailError("changed")
    original, question = tail[:2]
    if acknowledged:
        ack = ledger.get(out.key(data,mid,receipt=True),{})
        if ack.get("gmail_id") != digest(tail[3]) or ack.get("state") != "accepted" or ack.get("receipt") != "solution":
            raise MailError("changed")
    record = ledger.get(out.key(data,original,receipt=True),{})
    if (not _open_question(data,original,row) or out.key(data,original) in ledger
            or record.get("state") != "accepted" or record.get("receipt") != "clarify"
            or record.get("gmail_id") != digest(question) or record.get("thread") != digest(row["thread"])):
        raise MailError("changed")
    mailbox = account(mail.root)
    for key in (original,mid):
        check = current(writer,key,receipt_mailbox=mailbox)
        if (not check or not check["verified_direct"] or not check["pairable"] or not family.owner(data,check)
                or check["sender"].lower() != row["sender"].lower() or check["reply"].lower() != row["sender"].lower()
                or check["thread"] != row["thread"] or check["utc"] != data["rows"][key]["utc"]
                or check["size"] <= 0):
            raise MailError("changed")
    sent = out._matching_sent(writer,record,receipt_id=question)
    if not sent:
        raise MailError("changed")
    ask = BytesParser(policy=policy.default).parsebytes(base64.urlsafe_b64decode(sent["raw"]+"==="))
    reply = _payload(writer,mid,text)
    parent = str(ask["Message-ID"])
    refs = headers(reply,"References")
    if (not delivery.ID.fullmatch(parent) or headers(reply,"In-Reply-To") != [parent]
            or (refs and (len(refs)!=1 or refs[0].split()[-1:] != [parent]))
            or _one_part(reply) is not None):
        raise MailError("changed")
    payload = _payload(writer,original)
    if (str(ask["In-Reply-To"]) != delivery.reference(payload)
            or str(ask["To"]).lower() != row["sender"].lower() or ask.get("Cc")
            or str(ask["From"]).lower() != mailbox.lower()):
        raise MailError("changed")
    leaf = _one_part(payload)
    if not leaf:
        raise MailError("changed")
    _file_type(leaf, approved_limit(data, mail.root))
    # Gmail rotates attachmentId even between two reads of one message.
    # Bind the immutable message + MIME part and all other metadata. Use
    # the current download handle only for this read and hash the bytes.
    stable = leaf
    if "attachmentId" in leaf["body"] and re.fullmatch(r"[0-9]+(?:\.[0-9]+)*",leaf.get("partId","")):
        stable = dict(leaf,body={k:v for k,v in leaf["body"].items() if k!="attachmentId"})
    return (original,question,digest(json.dumps(stable,sort_keys=True))), leaf


def link_question(mail,data,mid,source):
    """Only the current instruction and a file flag enter classification."""
    row = data["rows"][mid]
    request, _ = split(source["text"])
    if (not request or not source.get("clarification_allowed") or source.get("clarification_only")
            or not any(_open_question(data,key,row) for key in data["rows"])):
        return None
    try:
        link, _ = _linked_file(mail,data,mid,mail.outbox.ready(mail,data),source["text"],acknowledged=False)
    except (MailError, ValueError, TypeError, KeyError):
        return None
    source.update(work=dict(request=request, files=True, forwarded=False, clarification=True),
                  allow_proposal=False)
    return link


def _verify(mail, data, mid, job, token, *, resume=False):
    cfg = data.get("documents")
    state = data.get("terra",{})
    entry = state.get("entries",{}).get(digest(mid),{})
    row = data["rows"].get(mid)
    now = mail.clock()
    if (not cfg or cfg["generation"]!=job["documents"] or not hourly.active(data)
            or not row or not cfg["since"] < row["utc"] <= now < row["utc"]+7200
            or not data.get("outgoing") or data.get("writer_error") or not data.get("receipts")
            or data["receipts"].get("interrupted") or now < data["retry"]
            or job["authority"]!=hourly.binding(data,mid) or state["binding"]!=job["binding"]
            or not job["source"].get("owner") or not job["candidate"] or not job["source"].get("work")
            or not family.owner(data,row) or family.member(data,row) or not row["pairable"]
            or entry.get("state")!="ready" or not entry.get("task") or entry.get("closed")
            or entry.get("work_token")!=token or entry.get("picture")
            or entry.get("work_status")!=("running" if token else "stopped" if resume else "waiting")
            or (job.get("link") and not _open_question(data,job["link"][0],row))
            or entry.get("thread")!=row["thread"] or not entry["until"]>now
            or data.get("notes",{}).get("drafts",{}).get(mid) or mail.stop.is_set()):
        raise MailError("cancelled")
    approved_limit(data, mail.root)
    return entry


def _source(mail, data, mid):
    out = mail.outbox
    ledger = out.records(mail)
    prior = ledger.get(out.key(data,mid,receipt=True),{})
    if (prior.get("state")!="accepted" or prior.get("receipt")!="solution"
            or out.key(data,mid) in ledger):
        raise MailError("duplicate")
    writer = out.ready(mail,data)
    row, part, copy = out.source(mail,data,mid,writer,auto=False,prior=prior)
    if (copy or not row.get("verified_direct") or not family.owner(data,row)
            or row["sender"].lower()!=row["reply"].lower()):
        raise MailError("unverified")
    return ledger, writer, row, part


def _finish(mail, data, mid, job, token, result, problem):
    entry = _verify(mail,data,mid,job,token)
    ledger,writer,row,part = _source(mail,data,mid)
    if job.get("link"):
        link, _ = _linked_file(mail,data,mid,writer,job["source"]["text"],acknowledged=True)
        if link != job["link"]:
            raise MailError("changed")
        # Recheck the end of the conversation after looking up the original.
        ledger,writer,row,part = _source(mail,data,mid)
    if problem:
        result = ("Ahoj Mílo,\n\n"+PROBLEMS[problem]+"\n\nÚkol zůstává otevřený.\n\nSamantha · AI asistentka",None)
    text, attachment = result
    envelope,msg = delivery.compose(account(mail.root),row,part,text,"",token,int(mail.clock()),
                                    True,document=attachment)
    _verify(mail,data,mid,job,token)
    status = mail.outbox.dispatch(mail,data,mid,writer,envelope,msg,ledger,work_problem=problem)
    entry["work_status"] = problem or status
    if problem or status!="accepted":
        entry["attention"] = True
    elif job.get("link"):
        data["terra"]["entries"][digest(job["link"][0])]["closed"] = True
    atomic_write_json(mail.path,data)


def resume_clarification(mail, mid, original, *, confirmed, inspect_copy):
    """Terminal only: finish a confirmed, stopped clarification before its first claim."""
    if confirmed is not True or not callable(inspect_copy):
        raise MailError("forbidden")
    with exclusive_file_lock(mail.root / "transaction",timeout=40):
        data = mail._load()
        row = data["rows"].get(mid)
        entry = data.get("terra",{}).get("entries",{}).get(digest(mid),{})
        if (not row or not data.get("documents") or not hourly.active(data)
                or entry.get("work_status")!="stopped" or "work_token" in entry or "work_input" in entry
                or not entry.get("automatic") or not entry.get("acknowledge") or not entry.get("task")
                or entry.get("closed") or not family.owner(data,row)):
            raise MailError("changed")
        assessment = mail.reviewer.detail(data,mid,account(mail.root)).get("assessment",{})
        mode = MODES.get(assessment.get("deliverable"))
        if (mode not in ("edit","design","scan") or assessment.get("handling")!="routine"
                or assessment.get("decision")!="reply" or receipts.kind(assessment)!="solution"):
            raise MailError("unverified")
        _,writer,_,_ = _source(mail,data,mid)
        text = preview(_payload(writer,mid))["text"]
        request, _ = split(text)
        link, _ = _linked_file(mail,data,mid,writer,text,acknowledged=True)
        if not request or link[0]!=original:
            raise MailError("changed")
        source = dict(owner=True, text=text, work=dict(request=request,files=True,clarification=True))
        job = dict(source=source,documents=data["documents"]["generation"],link=link,
                   authority=hourly.binding(data,mid),candidate=True,binding=data["terra"]["binding"])
        _verify(mail,data,mid,job,None,resume=True)
    _run(mail,mid,job,mode,inspect_copy=inspect_copy)


def run(mail, mid, job, mode):
    _run(mail,mid,job,mode,inspect_copy=None)


def _run(mail, mid, job, mode, *, inspect_copy):
    """Claim once under the mailbox lock. No lock during parsing and inference."""
    token = secrets.token_hex(16)
    lock = mail.root / "transaction"
    def authorized():
        _verify(mail,mail._load(),mid,job,token)
    try:
        with exclusive_file_lock(lock,timeout=40):
            data = mail._load()
            entry = _verify(mail,data,mid,job,None,resume=inspect_copy is not None)
            limit = approved_limit(data, mail.root)
            _,writer,_,_ = _source(mail,data,mid)
            entry.update(work_token=token,work_status="running")
            atomic_write_json(mail.path,data)
        result, problem = None, ""
        try:
            authorized()
            source = job["source"]
            request, context = split(source["text"])
            if job.get("link"):
                link, leaf = _linked_file(mail,mail._load(),mid,writer,source["text"],acknowledged=True)
                if link != job["link"] or mode not in ("edit","design","scan") or job.get("repeat"):
                    raise MailError("changed")
                authorized()
                doc, file_hash = _read_file(writer,link[0],leaf,limit=limit,scan=mode=="scan")
                context = ""
            else:
                doc, file_hash = read_input(writer,mid,source["text"],limit=limit,scan=mode=="scan")
            if (not request or request!=source["work"]["request"] or (mode in ("edit","design","scan") and doc is None)
                    or (source["work"]["files"] and not doc and not context)):
                raise ValueError
            if job.get("repeat"):
                latest = mail._load()
                repeat = source["work"].get("verified_repeat")
                if not repeat or _previous_request(mail,latest,latest["rows"][mid],context)!=repeat:
                    raise MailError("changed")
                request += "\nOvěřené vlastní zadání k opakování:\n" + repeat
                context = ""
            # Bind to this immutable Gmail message and the exact selected attachment.
            with exclusive_file_lock(lock, timeout=40):
                data = mail._load()
                entry = _verify(mail,data,mid,job,token)
                inputs = [mid,mode,request,context,file_hash]
                if job.get("link"):
                    inputs.append(job["link"])
                entry["work_input"] = digest(json.dumps(inputs))
                atomic_write_json(mail.path,data)
        except document_task.DocumentFailure as exc:
            problem = exc.stage
        except MailError as exc:
            if exc.code in ("cancelled","changed","reauth","scope","account"):
                raise
            problem = "input"
        except Exception:
            problem = "input"
        if not problem and mode == "scan":
            authorized()
            try:
                cleaned = scan_pdf.clean(doc, limit)
                result = ("Ahoj Mílo,\n\nposílám vyčištěnou kopii PDF. Zesvětlila jsem pozadí a potlačila "
                          "stíny papíru. Zkontroluj prosím drobné detaily proti originálu. "
                          "Kopie je obrazová, bez vyhledávací vrstvy.\n\nSamantha · AI asistentka",
                          ("upraveno.pdf", cleaned))
            except Exception:
                problem = "scan"
        elif not problem:
            try:
                result = document_task.perform(mail.reviewer.driver,job["binding"],mode,request,context,
                                               doc,authorized)
            except document_task.DocumentFailure as exc:
                problem = exc.stage
            except MailError as exc:
                problem = "review" if exc.code=="unverified" else "service"
            except ValueError:
                problem = "review"
            except Exception:
                problem = "service"
        if inspect_copy is not None:
            if problem:
                raise document_task.DocumentFailure(problem)
            if not result or not result[1] or inspect_copy(*result) is not True:
                raise MailError("unverified")
        with exclusive_file_lock(lock,timeout=40):
            _finish(mail,mail._load(),mid,job,token,result,problem)
    except Exception:
        # Keep the claim. An interrupted or uncertain send must never be resubmitted.
        try:
            with exclusive_file_lock(lock,timeout=40):
                data = mail._load()
                entry = data.get("terra",{}).get("entries",{}).get(digest(mid),{})
                if (entry.get("work_token") in (None, token) and not entry.get("closed")
                        and entry.get("work_status") in {"waiting","running"}):
                    entry.update(work_status="stopped",attention=True)
                    atomic_write_json(mail.path,data)
        except Exception:
            pass
        if inspect_copy is not None:
            raise
