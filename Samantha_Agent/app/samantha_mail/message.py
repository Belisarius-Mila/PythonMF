"""Gmail's parsed MIME tree is untrusted. Return only bounded display text."""
import base64
import re
from email import policy
from email.message import EmailMessage
from html.parser import HTMLParser

from . import MailError

HEADER_NAMES = ("From", "Subject", "Reply-To", "Auto-Submitted", "List-Id",
                "Content-Type", "Content-Disposition", "Sender", "List-Unsubscribe", "Precedence",
                "To", "Cc", "Bcc", "Delivered-To", "Authentication-Results", "Message-ID", "References",
                "X-Auto-Response-Suppress", "Return-Path", "Resent-From", "List-Post",
                "X-Autoreply", "X-Autorespond", "X-Loop", "List-Help", "List-Subscribe", "List-Owner")
CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff]")
PREVIEW_LIMIT = 8000
UNKNOWN = "Neznámá adresa. Zobrazené jméno nepotvrzuje totožnost."


def clean(text, limit=400):
    return " ".join(CONTROL.sub("", text).split())[:limit]


def headers(part, name):
    return [h["value"] for h in part.get("headers", []) if h["name"].lower() == name.lower()]


def address(part, name):
    values = headers(part, name)
    if not values:
        return "", ""
    raw = values[0]
    if len(values) != 1 or len(raw) > 1024 or CONTROL.search(raw) or "\n" in raw:
        return "", ""
    try:
        header = policy.default.header_factory(name, raw)
        entry, = header.addresses
        if (header.defects or not entry.username or not entry.domain or len(entry.addr_spec) > 320
                or not re.fullmatch(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+", entry.addr_spec)):
            return "", ""
        return clean(entry.display_name, 120), entry.addr_spec
    except (ValueError, IndexError, AttributeError, TypeError):
        return "", ""


def in_inbox(message):
    labels = set(message.get("labelIds", ()))
    return "INBOX" in labels and not labels.intersection({"SENT", "TRASH", "SPAM"})


def metadata(message, known=()):
    if not in_inbox(message):
        return None
    part = message.get("payload", {})
    name, sender = address(part, "From")
    reply = address(part, "Reply-To")[1] if headers(part, "Reply-To") else sender
    warnings = []
    if not sender or not reply:
        warnings.append("Nejednoznačná nebo neplatná adresa. Ověř hlavičky v Gmailu.")
        reply = ""
    elif sender.lower() != reply.lower():
        warnings.append("Reply-To se liší od odesílatele. Ověř adresu.")
    if headers(part, "Sender") and address(part, "Sender")[1].lower() != sender.lower():
        warnings.append("Hlavička Sender neodpovídá adrese From. Ověř původ zprávy.")
    if (re.search(r"(?:no|do[-_.]?not)[-_.]?reply", sender + reply, re.I)
            or headers(part, "List-Id") or headers(part, "List-Unsubscribe")
            or any(v.strip().lower() in {"bulk", "list", "junk"} for v in headers(part, "Precedence"))
            or any(v.strip().lower() != "no" for v in headers(part, "Auto-Submitted"))):
        warnings.append("Automatická nebo hromadná zpráva. Na tuto adresu neodpovídej.")
    subjects = headers(part, "Subject")
    if len(subjects) > 1:
        warnings.append("Více předmětů zprávy.")
    pairable = bool(sender and reply and not warnings)
    if sender.lower() not in known:
        warnings.append(UNKNOWN)
    thread = message.get("threadId", "")
    if not isinstance(thread, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", thread):
        thread = ""
    subject = clean(str(policy.default.header_factory("Subject", clean(subjects[0], 1024)))) if subjects else ""
    mime = " ".join(headers(part, "Content-Type") + headers(part, "Content-Disposition")).lower()
    return dict(name=name, sender=sender, reply=reply, warnings=warnings, subject=subject,
                thread=thread, pairable=pairable,
                utc=int(message["internalDate"]) // 1000, size=int(message.get("sizeEstimate", 0)),
                possible_files="mixed" in mime or "attachment" in mime or "filename" in mime,
                unread="UNREAD" in message["labelIds"])


class VisibleText(HTMLParser):
    hidden = {"script", "style", "head", "iframe", "object", "svg", "template", "noscript"}

    def __init__(self):
        super().__init__()
        self.skip = 0
        self.chunks = []

    def handle_starttag(self, tag, attrs):
        if tag in self.hidden:
            self.skip += 1
        if tag in {"p", "br", "div", "li", "tr"} and not self.skip:
            self.chunks.append("\n")

    def handle_endtag(self, tag):
        if tag in self.hidden and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.chunks.append(data)


def preview(payload):
    stack = [(payload, 0)]
    files, bodies = [], {}
    count = 0
    while stack:
        part, depth = stack.pop()
        count += 1
        if depth > 10 or count > 64:
            raise MailError("limit")
        kind = part.get("mimeType", "").lower()
        body = part.get("body", {})
        disposition = " ".join(headers(part, "Content-Disposition")).lower()
        if (part.get("filename") or "attachment" in disposition or body.get("attachmentId")
                or (not kind.startswith("multipart/") and kind not in {"text/plain", "text/html"})):
            filename = re.split(r"[/\\]", part.get("filename", ""))[-1]
            files.append(clean(filename, 140) or "Bez názvu")
        elif kind.startswith("multipart/"):
            if len(part["parts"]) + len(stack) + count > 64:
                raise MailError("limit")
            stack.extend((child, depth + 1) for child in reversed(part["parts"]))
        elif kind not in bodies and body.get("data"):
            mime = EmailMessage()
            mime["Content-Type"] = clean(next(iter(headers(part, "Content-Type")), kind))
            charset = mime.get_content_charset("utf-8")
            raw = base64.urlsafe_b64decode(body["data"] + "===")
            try:
                bodies[kind] = raw.decode(charset, errors="replace")
            except (LookupError, UnicodeError):
                bodies[kind] = raw.decode("utf-8", errors="replace")
    text = bodies.get("text/plain", "").strip()
    if not text and bodies.get("text/html"):
        reader = VisibleText()
        reader.feed(bodies["text/html"])
        reader.close()
        text = "".join(reader.chunks).strip()
    text = CONTROL.sub("", text.replace("\r\n", "\n").replace("\r", "\n"))
    return {"text": text[:PREVIEW_LIMIT], "truncated": len(text) > PREVIEW_LIMIT, "files": files}
