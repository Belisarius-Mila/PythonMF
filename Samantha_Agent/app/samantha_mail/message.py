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
# Match the beginning of a quoted block, including Czech Mail and Gmail dividers.
QUOTE_START = re.compile(
    r"(?im)^[-–—_\t \u00a0\u202f]*(?:"
    r"(?:začátek\s+)?přepos(?:í)?lan(?:é\s+zprávy|á\s+zpráva|ý\s+e-?mail|ého\s+e-?mailu)"
    r"|původní\s+(?:zpráva|e-?mail)|(?:begin\s+)?forwarded\s+(?:message|e-?mail)"
    r"|original\s+message|(?:from|od|odesílatel|odesláno)[^\S\n]*:|>)")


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
    quote_classes = {"gmail_quote", "gmail_quote_container", "yahoo_quoted", "moz-forward-container"}

    def __init__(self):
        super().__init__()
        self.skip = 0
        self.chunks = []

    def handle_starttag(self, tag, attrs):
        if tag in self.hidden:
            self.skip += 1
        quoted = tag == "blockquote"
        if tag == "div":
            attrs = dict(attrs)
            quoted = (self.quote_classes.intersection((attrs.get("class") or "").lower().split())
                      or (attrs.get("id") or "").lower() == "divrplyfwdmsg")
        if quoted and not self.skip:
            self.chunks.append("\n> ")
        if tag in {"p", "br", "div", "li", "tr"} and not self.skip:
            self.chunks.append("\n")

    def handle_endtag(self, tag):
        if tag in self.hidden and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.chunks.append(data)


def _body_text(part, kind):
    mime = EmailMessage()
    mime["Content-Type"] = clean(next(iter(headers(part, "Content-Type")), kind))
    charset = mime.get_content_charset("utf-8")
    raw = base64.urlsafe_b64decode(part["body"]["data"] + "===")
    try:
        text = raw.decode(charset, errors="replace")
    except (LookupError, UnicodeError):
        text = raw.decode("utf-8", errors="replace")
    if kind == "text/html":
        reader = VisibleText()
        reader.feed(text)
        reader.close()
        text = "".join(reader.chunks)
    return CONTROL.sub("", text.replace("\r\n", "\n").replace("\r", "\n")).strip()


def _alternative(choices):
    """Keep the plain version, recovering a quote boundary lost in conversion."""
    plain = next((item for item in choices if item[0] == "text/plain"), None)
    if not plain:
        return choices[0] if choices else None
    if len(choices) != 2 or len(plain[1]) > PREVIEW_LIMIT or QUOTE_START.search(plain[1]):
        return plain
    other = next((text for mime, text in choices if mime in ("text/html", "multipart/mixed",
                                                           "multipart/related")), "")
    boundary = QUOTE_START.search(other)
    if not boundary or boundary.start() > PREVIEW_LIMIT:
        return plain
    intro = other[:boundary.start()].strip()
    quote = other[boundary.start():].strip()
    if plain[1].split() == intro.split():
        return "text/plain", plain[1] + "\n" + quote
    # Some clients flatten the blockquote into plain text without any marker.
    # Restore the separation only when all visible words agree, in order.
    if (len(other) <= PREVIEW_LIMIT and quote.startswith(">")
            and plain[1].split() == intro.split() + quote[1:].split()):
        return "text/plain", other
    return plain


def preview(payload, *, include_size=False):
    """Keep ordered body fragments on both sides of files, never the file contents."""
    files = []
    sizes = []
    count = 0

    def visit(part, depth):
        nonlocal count
        count += 1
        if depth > 10 or count > 64:
            raise MailError("limit")
        kind = part.get("mimeType", "").lower()
        body = part.get("body", {})
        disposition = " ".join(headers(part, "Content-Disposition")).lower()
        if (part.get("filename") or "attachment" in disposition or body.get("attachmentId")
                or re.search(r"\bfilename\*?\s*=", disposition)
                or (not kind.startswith("multipart/") and kind not in {"text/plain", "text/html"})):
            filename = re.split(r"[/\\]", part.get("filename", ""))[-1]
            files.append(clean(filename, 140) or "Bez názvu")
            sizes.append(body.get("size"))
            return None
        if not kind.startswith("multipart/"):
            return kind, _body_text(part, kind) if body.get("data") else ""
        if len(part["parts"]) + count > 64:
            raise MailError("limit")
        children = [visit(child, depth + 1) for child in part["parts"]]
        if kind == "multipart/related":
            # Only the root is body text. Never interpret a sibling resource as an instruction.
            mime = EmailMessage()
            mime["Content-Type"] = next(iter(headers(part, "Content-Type")), kind)
            start = mime.get_param("start")
            if start:
                roots = [child for child, raw in zip(children, part["parts"])
                         if headers(raw, "Content-ID") == [start]]
                root = roots[0] if len(roots)==1 else None
            else:
                root = children[0] if children else None
            return (kind, root[1]) if root else None
        if kind != "multipart/mixed":
            choices = [item for item in children if item and item[1]]
            if kind == "multipart/alternative":
                return _alternative(choices)
            return next((item for item in choices if item[0] == "text/plain"), choices[0] if choices else None)
        # Some clients send adjacent plain and HTML versions without an
        # alternative container. A file always starts a new text block.
        blocks = [[]]
        for item in children:
            if item is None:
                blocks.append([])
            elif item[1]:
                blocks[-1].append(item)
        fragments = []
        for block in blocks:
            has_plain = any(mime == "text/plain" for mime, _ in block)
            quoted_plain = any(mime == "text/plain" and QUOTE_START.search(s) for mime, s in block)
            for mime, text in block:
                if has_plain and mime == "text/html":
                    # In a mixed block, HTML may be the forwarded message following
                    # a plain introduction. Only keep its explicitly quoted portion.
                    boundary = QUOTE_START.search(text)
                    if not boundary or quoted_plain:
                        continue
                    text = text[boundary.start():]
                fragments.append(text)
        return kind, "\n".join(fragments)

    result = visit(payload, 0)
    text = result[1] if result else ""
    detail = {"text": text[:PREVIEW_LIMIT], "truncated": len(text) > PREVIEW_LIMIT, "files": files}
    if include_size and len(sizes) == 1:
        detail["attachment_size"] = sizes[0]
    return detail
