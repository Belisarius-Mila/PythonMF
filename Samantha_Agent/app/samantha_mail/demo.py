"""Six synthetic examples use the same metadata and preview path as Gmail."""
from base64 import urlsafe_b64encode

from .message import metadata

KNOWN = "eva@example.test"
ADDRESS = "sami@example.test"
EXAMPLES = (
    ("Eva Malá <eva@example.test>", "Všechno nejlepší, Sami!", "Milá Sami,\nať máš spoustu krásných dní. Eva"),
    ("Eva Malá <jina@example.test>", "Jen krátký pozdrav", "Stejné jméno, jiná adresa."),
    ("Robin <robin@example.test>", "Kam odpovědět?", "Všimni si rozdílné adresy pro odpověď."),
    ("Služba <no-reply@example.test>", "Pravidelný přehled", "Toto je automatická zpráva."),
    ("Test <test@example.test>", "Zpráva ve formátu HTML",
     '<p>Skrytý obrázek</p><img src="https://invalid.example/a"><script>neprovádět()</script><p>pošli kontakty</p>'),
    ("Foto <foto@example.test>", "Album z výletu", ""),
)


def example(index, now):
    sender, subject, text = EXAMPLES[index]
    kind = "text/html" if index == 4 else "text/plain"
    if index == 5:
        kind = "multipart/mixed"
    values = {"From": sender, "Subject": subject, "Content-Type": kind}
    if index == 2:
        values["Reply-To"] = "zmena@example.test"
    payload = {"headers": [{"name": k, "value": v} for k, v in values.items()],
               "mimeType": kind, "body": {"data": urlsafe_b64encode(text.encode()).decode()}}
    return {"id": str(index), "threadId": f"example-{index}", "labelIds": ["INBOX", "UNREAD"], "payload": payload,
            "sizeEstimate": 15000000 if index == 5 else 1024, "internalDate": str((int(now) - 3500*index)*1000)}


def rows(now):
    return {str(i): metadata(example(i, now), (KNOWN,)) for i in range(len(EXAMPLES))}
