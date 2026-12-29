"""Local package identity, inventory lookup and image previews for the health panel."""

from __future__ import annotations

import hashlib
from io import BytesIO
import json
from pathlib import Path
import re

from PIL import Image, ImageOps

from app.health_records import inspect_file, require_profile
from app.lekarna.photo_import import DEFAULT_PHOTO_DIR, PHOTO_EXTENSIONS
from app.lekarna.service import load_active_domaci_leky, rank_domaci_leky


def package_refs(items):
    """Use the complete record, not its CSV row number, product name or SÚKL code."""
    counts = {}
    for item in items:
        digest = hashlib.sha256(json.dumps(vars(item), sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:24]
        counts[digest] = counts.get(digest, 0) + 1
        yield f"L{digest}-{counts[digest]}", item


def _photo(source):
    parts = Path(source).parts
    if len(parts) != 2 or parts[0] != DEFAULT_PHOTO_DIR.name or DEFAULT_PHOTO_DIR.is_symlink():
        return None
    path = DEFAULT_PHOTO_DIR / parts[1]
    if path.suffix.lower() not in PHOTO_EXTENSIONS or path.is_symlink() or not path.is_file():
        return None
    return path


def has_photo(item):
    return _photo(item.zdroj) is not None


def thumbnail(profile, reference):
    require_profile(profile)
    if not re.fullmatch(r"L[0-9a-f]{24}-[1-9][0-9]*", reference):
        raise ValueError("Neplatný odkaz na balení.")
    for ref, item in package_refs(load_active_domaci_leky()):
        if ref != reference:
            continue
        path = _photo(item.zdroj)
        if path is None or path.stat().st_size > 16 * 1024 * 1024:
            break
        if path.suffix.lower() == ".heic":
            from pillow_heif import register_heif_opener
            register_heif_opener()
        try:
            with Image.open(path) as img:
                if img.width * img.height > 25_000_000:
                    break
                img.thumbnail((480, 360))
                preview = ImageOps.exif_transpose(img).convert("RGB")
                preview.info.clear()
                output = BytesIO()
                preview.save(output, "JPEG", quality=85)
                return output.getvalue()
        except (OSError, Image.DecompressionBombError):
            break
    raise ValueError("Náhled tohoto balení už není dostupný.")


def inventory_search(profile, query, expiry, make_rows):
    """An explicit local search, independent of clinical intent and model access."""
    require_profile(profile)
    if len(query) > 240 or expiry not in {"all", "unknown", "expired", "valid"}:
        raise ValueError("Uprav hledání v domácí evidenci.")
    items = load_active_domaci_leky()
    rows = make_rows(items, profile)
    if query.strip():
        by_item = {id(item): row for item, row in zip(items, rows)}
        rows = [by_item[id(match.lek)] for match in rank_domaci_leky(query, items, len(items))]
    return {"items": [row for row in rows if expiry == "all" or row["expiry_state"] == expiry]}


def label_expiry(text):
    """Offer one unambiguous date with an explicit expiry label, never a batch date."""
    dates = re.findall(
        r"\b(?:EXP(?:IRACE)?|POUŽITELNÉ DO|POUZITELNE DO|PLATNOST DO)[. :\-]*"
        r"(0?[1-9]|1[012])\s*[./-]\s*(20\d\d)\b", text, re.IGNORECASE)
    choices = {f"{int(month):02d}/{year}" for month, year in dates}
    return next(iter(choices)) if len(choices) == 1 else ""


def inspect_package(original):
    """Read a box locally. OCR suggestions are editable and never change stock."""
    from app.lekarna.auto_import import suggest_metadata_from_ocr

    if original.startswith(b"%PDF"):
        raise ValueError("Vyber fotografii krabičky.")
    parsed = inspect_file(original)
    text = parsed["transcript"]
    lines = tuple(line for line in text.splitlines()
                  if not re.match(r"^\s*(?:EXP(?:IRACE)?|LOT|ŠARŽE|POUŽITELNÉ DO|PLATNOST DO)\b", line, re.I))
    guess = suggest_metadata_from_ocr(lines)
    # OCR may misread digits even on clean print. Require a manual transcription.
    return {"name": guess["nazev"][:160], "form": guess["forma"][:100],
            "text": text[:1800], "expiry": label_expiry(text), "warning": parsed["warning"]}


def case_turn(question, result, products):
    """Reproduce visible order for ordinal follow-ups. Never send local shelves or files."""
    fields = ("summary", "medicine_notice", "possibilities", "next_steps", "examinations",
              "warning_signs", "questions", "excluded")
    lines = [" ".join(question.split())[:1600]]
    if products and not result.get("medicines"):
        lines.append("Neověřené údaje z dotazu: " + json.dumps(products, ensure_ascii=False))
    items = [*result.get("medicines", []), *result.get("inventory_matches", [])]
    for index, row in enumerate(items, 1):
        info = [row.get(k) for k in ("ref", "kind", "name", "strength", "form", "code", "expiry")]
        if not row.get("kind") or row.get("inventory_only"):
            info.append("pouze evidence")
        if row.get("verify_package"):
            info.append("nepotvrzené balení")
        info.extend([row.get("reason", "")[:300], row.get("caution", "")[:300]])
        lines.append(f"{index}. " + " · ".join(v for v in info if v))
    for key in fields:
        value = result.get(key)
        if value:
            lines.extend(value if isinstance(value, list) else [value])
    return "\n".join(lines)[:8000]
