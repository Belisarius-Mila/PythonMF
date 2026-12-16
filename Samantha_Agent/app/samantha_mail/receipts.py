"""Acknowledgements use fixed wording. Terra classifies the request, never the recipient."""
import re

from . import family, MailError
from .drafts import decorate
from .local import digest
from .message import headers

KINDS = ("message", "information", "solution")
SIZE_PROBLEMS = {
    "size": "Příloha je větší než 20 MB. Pošli mi prosím menší soubor.",
    "upgrade": "Příloha překročila původní limit 900 kB. V Poště Samanthy povol dokumenty do 20 MB "
               "a pošli mi prosím novou zprávu.",
}
QUESTIONS = ("clarify", "attachment", *SIZE_PROBLEMS)
TASKS = {"information", "solution"}


def kind(result):
    value = result.get("receipt")
    if (value not in KINDS or result.get("handling") == "blocked"
            or result.get("decision") == "review"):
        return ""
    if result.get("deliverable") == "clarify":
        if (value == "message" and result.get("handling")=="routine"
                and result.get("kind")=="request" and result.get("decision")=="reply"):
            if result.get("size_problem") in SIZE_PROBLEMS:
                return result["size_problem"]
            return "attachment" if result.get("missing_file") else "clarify"
        return ""
    if result.get("handling") == "chatgpt" and value == "message":
        return "solution"
    return value


def text(value, relative):
    if value in SIZE_PROBLEMS and not relative:
        return "Ahoj Mílo,\n\nzprávu jsem dostala. " + SIZE_PROBLEMS[value]
    if value == "attachment" and not relative:
        return ("Ahoj Mílo,\n\nzadání jsem dostala, ale v této zprávě mi chybí soubor k úpravě. "
                "Pošli mi prosím zadání i přílohu společně v jednom e-mailu.")
    if value == "clarify" and not relative:
        return ("Ahoj Mílo,\n\nzprávu jsem dostala. Co přesně mám udělat a co ti mám poslat zpět? "
                "Stačí mi krátká věta nad přeposlanou zprávou. Třeba „Sami, připrav mi návrh odpovědi.“ "
                "Pokud už jsi mi poslal jeden soubor, odpověz přímo na tuto zprávu ze stejné adresy. "
                "Jinak ho prosím přilož k zadání.")
    if value not in KINDS:
        raise MailError("invalid")
    body = ("Ahoj,\n\nděkuji, zpráva mi v pořádku dorazila." if relative else
            "Dobrý den,\n\nděkuji za zprávu. Potvrzuji, že jsem ji obdržela.")
    if value in TASKS:
        what = "Požadované informace" if value == "information" else "Řešení"
        body += f" {what} {'ti pošlu' if relative else 'Vám zašlu'}, jakmile budu mít vše připravené."
    return body


def identity(address):
    local, _, domain = address.lower().partition("@")
    if domain in {"gmail.com", "googlemail.com"}:
        return local.split("+")[0].replace(".", "") + "@gmail.com"
    return address.lower()


def permits(data, mid, row, mailbox, now):
    state = data.get("receipts")
    return bool(state and data.get("outgoing") and not state.get("interrupted")
                and state["since"] < row["utc"] <= now and now - row["utc"] < 7200
                and row["thread"] and identity(row["sender"]) != identity(mailbox)
                and decorate(row, data["notes"], mid, mailbox)["pairable"]
                and not data["notes"].get("drafts", {}).get(mid)
                and (not family.member(data, row) or family.permits(data, mid, row, mailbox, now)))


def direct(message, row, mailbox):
    part = message["payload"]
    sender = row["sender"].lower()
    local = sender.split("@")[0]
    paths = [v.strip().lower() for v in headers(part, "Return-Path")]
    if (paths not in ([f"<{sender}>"], [sender])
            or {"CATEGORY_PROMOTIONS", "CATEGORY_SOCIAL"}.intersection(message["labelIds"])
            or re.search(r"^(mailer-daemon|postmaster|bounces?)(?:$|[-+_.])|^owner-|-request$", local)
            or any("multipart/report" in v.lower() for v in headers(part, "Content-Type"))
            or any(headers(part, name) for name in ("X-Autoreply", "X-Autorespond", "X-Loop",
                                                    "List-Help", "List-Subscribe", "List-Owner"))):
        return False
    return family.authenticated(part, sender, mailbox)


def guard(ledger, row, original, now):
    """Include unknown attempts and redelivered Message-IDs in the loop protection."""
    sender = digest(identity(row["sender"]))
    source = digest(sender + ":" + original)
    recent = [item for item in ledger.values() if item.get("source") and item["utc"] > now - 3600]
    if any(item.get("source") == source for item in ledger.values()):
        raise MailError("duplicate")
    if len(recent) >= 30 or sum(item["sender"] == sender for item in recent) >= 5:
        raise MailError("limit")
    return dict(sender=sender, source=source)
