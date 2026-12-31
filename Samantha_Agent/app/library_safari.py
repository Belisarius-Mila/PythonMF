"""One explicit public URL in, one passive article preview out, via macOS Shortcuts."""

from __future__ import annotations

import ipaddress
import re
import socket
import subprocess
import threading
import unicodedata
from urllib.parse import urlsplit

from app import library_reader

SHORTCUT_NAME = "Knihovna – Čtečka Safari"
CLI = "/usr/bin/shortcuts"
RUNNING = threading.Lock()
UNAVAILABLE = "Na Macu není dostupná jednoznačná zkratka Knihovna – Čtečka Safari. Vlož obsah Čtečky ručně."
FAILED = "Čtečka na Macu článek nepředala. Zkontroluj oprávnění Zkratek na Macu nebo vlož článek ručně."


def _public_url(value: str) -> str:
    """Only submit a single public HTTPS destination to the named shortcut."""
    url = library_reader.web_url(value)
    parsed = urlsplit(url)
    host = parsed.hostname or ""
    if (
        parsed.scheme != "https"
        or parsed.port not in (443, None)
        or "." not in host
        or host.endswith((".local", ".internal", ".localhost", ".home.arpa"))
        or any(c.isspace() or not c.isprintable() for c in url)
    ):
        raise ValueError("Pro Čtečku na Macu zadej veřejnou adresu https://. Jinak vlož obsah ručně.")
    try:
        # Use the same ASCII host for the lookup and the handoff to Safari.
        host = host.encode("idna").decode("ascii")
        if not re.fullmatch(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}", host):
            raise ValueError()
        answers = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
        if not answers or any(not ipaddress.ip_address(row[4][0]).is_global for row in answers):
            raise ValueError()
    except (OSError, ValueError) as exc:
        raise ValueError(
            "Veřejnou adresu webu se nepodařilo ověřit. Zkontroluj URL nebo vlož článek ručně."
        ) from exc
    return parsed._replace(netloc=host).geturl()


def _installed_id() -> str:
    # Apple's list can contain decomposed Czech names. Never run an ambiguous name.
    result = subprocess.run(
        [CLI, "list", "--show-identifiers"],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        timeout=10,
        check=True,
    )
    names = unicodedata.normalize("NFC", result.stdout.decode("utf-8"))
    pattern = re.escape(SHORTCUT_NAME) + r" \(([a-fA-F0-9]{8}(?:-[a-fA-F0-9]{4}){3}-[a-fA-F0-9]{12})\)"
    matches = [match[1] for line in names.splitlines() if (match := re.fullmatch(pattern, line))]
    if len(matches) != 1:
        raise ValueError(UNAVAILABLE)
    return matches[0]


def preview(url: str, *, timeout: float = 120.0) -> dict:
    """Run the approved shortcut once. Never submit the URL in argv or store raw output."""
    if not RUNNING.acquire(blocking=False):
        raise ValueError("Čtečka už pracuje. Zkontroluj případnou výzvu na Macu.")
    try:
        address = _public_url(url)
        try:
            identifier = _installed_id()
        except (OSError, UnicodeError, subprocess.SubprocessError) as exc:
            raise ValueError(UNAVAILABLE) from exc
        try:
            result = subprocess.run(
                [CLI, "run", identifier],
                input=address.encode("utf-8"),
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                timeout=timeout,
                check=True,
            )
            if len(result.stdout) > library_reader.MAX_SOURCE:
                raise ValueError("Výsledek Čtečky je příliš velký. Vlož pouze text článku.")
            title, separator, body = result.stdout.decode("utf-8-sig").partition("\n")
        except subprocess.TimeoutExpired as exc:
            raise ValueError(
                "Čekání na Čtečku vypršelo. Zkontroluj výzvy na Macu nebo vlož text ručně."
            ) from exc
        except (OSError, UnicodeError, subprocess.SubprocessError) as exc:
            raise ValueError(FAILED) from exc
        if (
            not separator
            or not title.strip()
            or len(title) > 1000
            or not re.search(r"<(?:html|p|article|div)\b", body, re.I)
        ):
            raise ValueError(FAILED)
        if re.match(
            r"^(just a moment|access denied|403 forbidden|ověřte, že jste člověk)", title.strip(), re.I
        ):
            raise ValueError(FAILED)
        return library_reader.prepare(url.strip(), title=title.strip(), markup=body)
    finally:
        RUNNING.release()
