"""Read exact medicinal product records and current leaflets from SÚKL."""

from __future__ import annotations

import json
from io import BytesIO
import re
import ssl
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, HTTPSHandler, build_opener

import certifi
import pdfplumber

from app.lekarna.download_intake import normalize_for_match
from app.lekarna.sukl_dlp import exact_product_codes, matches_product_form

API = "https://prehledy.sukl.cz/dlp/v1/"
OTC = {"F", "V"}
PRESCRIPTION = {"R", "C", "L"}
ALLOWED_HOSTS = {"prehledy.sukl.cz", "www.ema.europa.eu"}


def _check_url(url):
    address = urlsplit(url)
    if (address.scheme != "https" or address.hostname not in ALLOWED_HOSTS
            or address.username is not None or address.port not in {None, 443}):
        raise ValueError("Neověřený zdroj údajů o léku.")


class _OfficialRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        _check_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _official_open(url, *, timeout):
    context = ssl.create_default_context(cafile=certifi.where())
    return build_opener(HTTPSHandler(context=context), _OfficialRedirects()).open(url, timeout=timeout)


def _get(url, limit, *, opener):
    _check_url(url)
    with opener(url, timeout=7) as response:
        _check_url(response.geturl())
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError("Příbalová informace překročila velikost pilotu.")
    return data


def _label(value):
    return " ".join(str(value or "").split())[:230]


def _strength_key(value):
    # Retain decimal separators and ratios. 1.5 mg and 15 mg must never compare equal.
    return re.sub(r"\s+", "", value.casefold().replace(",", ".").replace("µ", "μ"))


def _leaflet_text(original):
    if not original.startswith(b"%PDF-"):
        return ""
    with pdfplumber.open(BytesIO(original)) as pdf:
        # National PIL usually begins on page one. Centralised medication
        # documents can also contain a leaflet near the end of the document.
        first = pdf.pages[:8]
        last = pdf.pages[-10:] if len(pdf.pages) > 8 else []
        leading = "\n".join(page.extract_text() or "" for page in first)
        if len(leading.strip()) < 180:
            return ""
        trailing = "\n".join(page.extract_text() or "" for page in last)
        return (leading[:17000] + "\n" + trailing[:6200]).strip()


def verified_product(candidate, home_item=None, *, opener=None):
    """Return verified facts or no option. Do not treat package registration as an indication."""
    opener = opener or _official_open
    kind = candidate["kind"]
    dispensing = PRESCRIPTION if kind == "doctor" else OTC
    if kind == "check":
        dispensing = OTC | PRESCRIPTION
    identity = (home_item or {}) if kind == "home" else candidate
    form = identity.get("form", "")
    if kind in {"home", "check"} and not all(identity.get(field) for field in ("name", "strength", "form")):
        return None
    if kind == "home":
        codes = [home_item["sukl_code"]] if home_item else []
    else:
        codes = _catalog_codes(candidate, form, dispensing)
    for code in codes:
        if not re.fullmatch(r"[0-9]{7}", code):
            continue
        try:
            data = json.loads(_get(API + f"lecive-pripravky/{code}", 240000, opener=opener))
            if not isinstance(data, dict) or str(data.get("kodSUKL")) != code or data.get("stavRegistraceKod") != "R":
                continue
            status = data.get("zpusobVydejeKod")
            if status not in dispensing:
                continue
            official_name, strength = _label(data.get("nazev")), _label(data.get("sila"))
            package = _label(data.get("doplnek"))
            if not official_name or not strength:
                continue
            if (normalize_for_match(official_name) != normalize_for_match(identity["name"])
                    or _strength_key(strength) != _strength_key(identity["strength"])
                    or not matches_product_form(form, _label(data.get("lekovaFormaKod")), package)):
                continue
            source = API + f"dokumenty/{code}/pil"
            leaflet = _leaflet_text(_get(source, 2_500_000, opener=opener))
            if not leaflet:
                continue
        except (OSError, ValueError, UnicodeError, pdfplumber.utils.exceptions.PdfminerException):
            continue
        return {"code": code, "kind": kind, "name": official_name, "strength": strength,
                "form": form, "prescription": status in PRESCRIPTION, "package": package, "source": source, "leaflet": leaflet,
                "location": home_item.get("location", "") if home_item else "",
                "restriction": home_item.get("restriction", "") if home_item else ""}
    return None


def _catalog_codes(candidate, form, dispensing):
    proposed = candidate["code"]
    if re.fullmatch(r"[0-9]{7}", proposed):
        yield proposed
    for code in exact_product_codes(candidate["name"], candidate["strength"], form, dispensing=dispensing):
        if code != proposed:
            yield code
