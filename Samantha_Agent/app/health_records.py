"""Local document archive for the two household health profiles."""

from __future__ import annotations

from contextlib import closing
from datetime import date
import hashlib
from io import BytesIO
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import tempfile
import threading
import unicodedata

from PIL import Image, ImageOps

from app.documents.vault import extract_text, safe_filename
from app.family_calendar import age_on_date, load_family_people
from app.file_persistence import atomic_replace_text_under_external_lock


PROFILES = {"mila": "Míla", "jana": "Jana"}
ARCHIVE_PATH = Path.home() / "Library" / "Application Support" / "Samantha" / "Health" / "records.sqlite3"
MAX_DOCUMENT_BYTES = 6 * 1024 * 1024
MAX_TEXT_CHARS = 100_000
_IMAGE_FORMATS = {"JPEG": ".jpg", "PNG": ".png", "HEIF": ".heic"}
_MEDIA_TYPES = {".jpg": "image/jpeg", ".png": "image/png", ".heic": "image/heic", ".pdf": "application/pdf"}
_OCR_SLOT = threading.BoundedSemaphore()
_ADVICE_PROFILE_SCHEMA = """
CREATE TABLE IF NOT EXISTS advice_profiles (
    profile TEXT PRIMARY KEY, birth_date TEXT NOT NULL, person_id TEXT NOT NULL,
    medication TEXT NOT NULL, risks TEXT NOT NULL, confirmed_on TEXT NOT NULL DEFAULT ''
)
"""
_SCHEMA = """
CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY,
    profile TEXT NOT NULL,
    title TEXT NOT NULL,
    exam_date TEXT NOT NULL,
    imported_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    transcript TEXT NOT NULL,
    filename TEXT NOT NULL,
    sha256 TEXT NOT NULL,
    original BLOB NOT NULL,
    UNIQUE (profile, sha256)
);
CREATE VIRTUAL TABLE IF NOT EXISTS reports_fts USING fts5(
    title, transcript, content='reports', content_rowid='id', tokenize='unicode61 remove_diacritics 2'
);
CREATE TRIGGER IF NOT EXISTS reports_after_insert AFTER INSERT ON reports BEGIN
    INSERT INTO reports_fts(rowid, title, transcript) VALUES (new.id, new.title, new.transcript);
END;
CREATE TRIGGER IF NOT EXISTS reports_after_title_update AFTER UPDATE OF title ON reports BEGIN
    INSERT INTO reports_fts(reports_fts, rowid, title, transcript)
        VALUES ('delete', old.id, old.title, old.transcript);
    INSERT INTO reports_fts(rowid, title, transcript) VALUES (new.id, new.title, new.transcript);
END;
"""


def require_profile(value: str) -> str:
    if value not in PROFILES:
        raise ValueError("Vyber Mílu nebo Janu.")
    return value


def _image_for_file(original: bytes) -> Image.Image:
    formats = ["JPEG", "PNG"]
    if original[4:8] == b"ftyp":
        from pillow_heif import register_heif_opener

        register_heif_opener()
        formats.append("HEIF")
    return Image.open(BytesIO(original), formats=formats)


def _file_suffix(original: bytes) -> str:
    if not original or len(original) > MAX_DOCUMENT_BYTES:
        raise ValueError("Vyber soubor o velikosti nejvýše 6 MiB.")
    if original.startswith(b"%PDF-") and b"%%EOF" in original[-2048:]:
        return ".pdf"
    try:
        with _image_for_file(original) as image:
            if image.width * image.height > 25_000_000 or getattr(image, "n_frames", 1) != 1:
                raise ValueError("Použij jednu fotografii o velikosti nejvýše 25 megapixelů.")
            suffix = _IMAGE_FORMATS[image.format]
            image.verify()
            return suffix
    except (OSError, Image.DecompressionBombError) as exc:
        raise ValueError("Soubor se nepodařilo načíst jako PDF, JPEG, PNG nebo HEIC.") from exc



_REPORT_HEADINGS = (
    (r"propousteci zprava", "Propouštěcí zpráva"),
    (r"laboratorni (?:zprava|vysledky|vysetreni|nalezy)", "Laboratorní výsledky"),
    (r"neurologick[ae] (?:zprava|vysetreni|nalez)", "Neurologické vyšetření"),
    (r"kardiologick[ae] (?:zprava|vysetreni|nalez)", "Kardiologické vyšetření"),
    (r"ortopedick[ae] (?:zprava|vysetreni|nalez)", "Ortopedické vyšetření"),
    (r"ambulantni (?:zprava|nalez)", "Ambulantní zpráva"),
)
_IMAGING = {"mr": "MRI", "mri": "MRI", "ct": "CT", "rtg": "RTG", "uz": "Ultrazvuk",
            "ultrazvuk": "Ultrazvuk", "sonografie": "Ultrazvuk", "ekg": "EKG"}
_IMAGING_REGIONS = (
    (r"\bmozk\w*\b", "mozku"),
    (r"\bhlav\w*\b", "hlavy"),
    (r"\b(?:kolen\w*|kolenn\w*)\b", "kolene"),
    (r"\b(?:ramen\w*|ramenn\w*)\b", "ramene"),
    (r"\b(?:brisn\w*|brich\w*)\b", "břicha"),
    (r"\bhrudn(?:ik\w*)\b", "hrudníku"),
)


def _exam_region(heading: str) -> str:
    parts = []
    if re.search(r"\b(?:pater\w*|krcn\w*|hrudni\s+pater\w*|bedern\w*)\b", heading):
        for pattern, label in ((r"\b(?:c|krcn\w*)\b", "krční"),
                               (r"\b(?:th|hrudn\w*)\b", "hrudní"),
                               (r"\b(?:ls|l/s|l|bedern\w*)\b", "bederní")):
            if re.search(pattern, heading):
                parts.append(label)
        if parts:
            joined = ", ".join(parts[:-1]) + " a " + parts[-1] if len(parts) > 1 else parts[0]
            return f"{joined} páteře"
        if re.search(r"\bpater\w*\b", heading):
            return "páteře"
    return next((label for pattern, label in _IMAGING_REGIONS if re.search(pattern, heading)), "")


def suggest_report_title(transcript: str) -> str:
    """Use exam headings and recognized document types as editable title suggestions."""
    generic_exam = ""
    for raw in transcript[:4200].splitlines()[:36]:
        # Fold accents for matching imperfect OCR, then use controlled Czech labels.
        text = unicodedata.normalize("NFKD", raw.strip().casefold())
        text = "".join(char for char in text if not unicodedata.combining(char))
        text = re.sub(r"^(?:(?:nalez|vysetreni|nazev|typ|popis)\s*:\s*)+", "", text)
        for pattern, label in _REPORT_HEADINGS:
            if re.match(pattern + r"\b", text):
                return label
        exam = re.match(r"(mri|mr|ct|rtg|uz|ultrazvuk|sonografie|ekg)\b\s*[:–-]?\s*(.*)", text)
        if exam:
            title = _IMAGING[exam[1]]
            region = _exam_region(exam[2])
            if region:
                return f"{title} {region}"
            if not generic_exam:
                generic_exam = f"{title} – vyšetření"
    return generic_exam or ("Lékařská zpráva" if transcript.strip() else "Zdravotní dokument")


def _clean_title(title: str) -> str:
    title = title.strip()
    if not title or len(title) > 160:
        raise ValueError("Název zprávy musí mít 1 až 160 znaků.")
    return title

def inspect_file(original: bytes) -> dict:
    suffix = _file_suffix(original)
    if not _OCR_SLOT.acquire(blocking=False):
        raise ValueError("Právě se čte jiná zpráva. Zkus to za chvíli.")
    try:
        with tempfile.TemporaryDirectory(prefix="samantha-health-") as temporary:
            source = Path(temporary) / ("report" + suffix)
            if suffix == ".pdf":
                source.write_bytes(original)
                transcript = extract_text(source).text
            else:
                search_path = os.pathsep.join((os.environ.get("PATH", os.defpath), "/opt/homebrew/bin", "/usr/local/bin"))
                tesseract = shutil.which("tesseract", path=search_path)
                if not tesseract:
                    return {"transcript": "", "media_type": _MEDIA_TYPES[suffix], "suggested_title": suggest_report_title(""),
                            "warning": "Tesseract není dostupný. Text můžeš doplnit ručně."}
                with _image_for_file(original) as image:
                    source = source.with_suffix(".png")
                    ImageOps.exif_transpose(image).convert("RGB").save(source)
                result = subprocess.run(
                    [tesseract, str(source), "stdout", "-l", "ces", "--psm", "6"],
                    capture_output=True, timeout=30, check=True,
                )
                transcript = result.stdout.decode("utf-8", errors="replace")
    except (OSError, subprocess.SubprocessError):
        transcript = ""
    finally:
        _OCR_SLOT.release()
    return {
        "transcript": transcript.strip()[:MAX_TEXT_CHARS],
        "media_type": _MEDIA_TYPES[suffix],
        "suggested_title": suggest_report_title(transcript),
        "warning": "" if transcript.strip() else "Text nešel přečíst. Můžeš ho doplnit ručně a uložit originál.",
    }


class HealthArchive:
    def __init__(self, path: Path = ARCHIVE_PATH):
        self.path = path

    def _open(self, *, write: bool = False) -> sqlite3.Connection:
        if write:
            self.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        location = self.path.as_uri() + ("?mode=rwc" if write else "?mode=ro")
        connection = sqlite3.connect(location, uri=True)
        connection.row_factory = sqlite3.Row
        return connection

    def advisor_profile(self, profile: str, *, changes: dict | None = None) -> dict:
        require_profile(profile)
        today = date.today()
        names = {"míla", "miloslav"} if profile == "mila" else {"jana"}
        people = {item.person_id: item for item in load_family_people()
                  if item.active and item.birth_date and item.display_name.casefold() in names}
        data = dict.fromkeys(("birth_date", "person_id", "medication", "risks"), "")
        confirmed_on = ""
        if changes is not None:
            for key, value in changes.items():
                if key not in data or not isinstance(value, str) or len(value) > 1000 or "\0" in value:
                    raise ValueError("Neplatný údaj zdravotního profilu.")
                data[key] = value.strip()
            if data["birth_date"] and (not re.fullmatch(r"\d{4}-\d{2}-\d{2}", data["birth_date"])
                                       or not _valid_date(data["birth_date"])
                                       or not 0 <= age_on_date(date.fromisoformat(data["birth_date"]), today) <= 125):
                raise ValueError("Zadej platné datum narození.")
            if data["person_id"] and data["person_id"] not in people:
                raise ValueError("Vybranou osobu v kalendáři nelze ověřit.")
            with closing(self._open(write=True)) as connection, connection:
                connection.executescript(_SCHEMA)
                connection.execute(_ADVICE_PROFILE_SCHEMA)
                if "confirmed_on" not in {row["name"] for row in connection.execute("PRAGMA table_info(advice_profiles)")}:
                    connection.execute("ALTER TABLE advice_profiles ADD COLUMN confirmed_on TEXT NOT NULL DEFAULT ''")
                confirmed_on = today.isoformat()
                connection.execute(
                    """INSERT INTO advice_profiles(profile,birth_date,person_id,medication,risks,confirmed_on)
                       VALUES(?,?,?,?,?,?) ON CONFLICT(profile) DO UPDATE SET
                       birth_date=excluded.birth_date, person_id=excluded.person_id,
                       medication=excluded.medication, risks=excluded.risks,
                       confirmed_on=excluded.confirmed_on""", (profile, *data.values(), confirmed_on))
        elif self.path.is_file():
            with closing(self._open()) as connection:
                if connection.execute("SELECT 1 FROM sqlite_master WHERE name='advice_profiles'").fetchone():
                    row = connection.execute("SELECT * FROM advice_profiles WHERE profile=?", (profile,)).fetchone()
                    if row:
                        data.update({key: row[key] for key in data})
                        confirmed_on = dict(row).get("confirmed_on", "")
        person = people.get(data["person_id"])
        if not data["person_id"] and len(people) == 1:
            person = next(iter(people.values()))
        birth = date.fromisoformat(data["birth_date"]) if data["birth_date"] else person.birth_date if person else None
        return {**data, "confirmed_on": confirmed_on, "age": age_on_date(birth, today) if birth else None,
                "age_source": "profile" if data["birth_date"] else "calendar" if person else "",
                "calendar_choices": [{"id": item.person_id, "label": " · ".join(filter(None, (item.display_name, item.relation)))}
                                     for item in people.values()]}

    def store(self, *, profile: str, original: bytes, filename: str,
              title: str, exam_date: str, transcript: str) -> dict:
        require_profile(profile)
        suffix = _file_suffix(original)
        title = _clean_title(title)
        if len(transcript) > MAX_TEXT_CHARS:
            raise ValueError("Přepis je příliš dlouhý.")
        if exam_date and (not re.fullmatch(r"\d{4}-\d{2}-\d{2}", exam_date) or not _valid_date(exam_date)):
            raise ValueError("Datum vyšetření musí být platné datum.")
        name = safe_filename(Path(filename[:250]).stem + suffix)
        sha256 = hashlib.sha256(original).hexdigest()
        with closing(self._open(write=True)) as connection, connection:
            connection.executescript(_SCHEMA)
            result = connection.execute(
                """INSERT INTO reports(profile, title, exam_date, transcript, filename, sha256, original)
                   VALUES(?, ?, ?, ?, ?, ?, ?) ON CONFLICT(profile, sha256) DO NOTHING""",
                (profile, title, exam_date, transcript.strip(), name, sha256, original),
            )
            row = connection.execute(
                "SELECT id FROM reports WHERE profile = ? AND sha256 = ?", (profile, sha256),
            ).fetchone()
            saved = {"id": row["id"], "created": result.rowcount == 1}
        self.advisor_snapshot(profile)
        return saved

    def search(self, profile: str, query: str = "", *, before_id: int = 0) -> list[dict]:
        require_profile(profile)
        if len(query) > 240:
            raise ValueError("Hledaný text může mít nejvýše 240 znaků.")
        if not self.path.is_file():
            return []
        words = re.findall(r"[^\W_]+(?:/[^\W_]+)*", query, re.UNICODE)
        if query.strip() and not words:
            return []
        match = " AND ".join(f'"{word}"' for word in words)
        with closing(self._open()) as connection:
            rows = connection.execute(
                """SELECT id, title, exam_date, imported_at FROM reports
                   WHERE profile = ? AND (? = 0 OR id < ?)
                     AND (? = '' OR id IN (SELECT rowid FROM reports_fts WHERE reports_fts MATCH ?))
                   ORDER BY id DESC LIMIT 51""",
                (profile, before_id, before_id, match, match or '""'),
            )
            return [dict(row) for row in rows]

    def advisor_snapshot(self, profile: str) -> tuple[str, list[dict]]:
        """Materialize one profile's complete transcripts from the authoritative archive."""
        require_profile(profile)
        heading = "# Zdravotní zprávy\n"
        if not self.path.is_file():
            return heading, []
        target = self.path.with_name(f"{self.path.stem}-{profile}.md")
        with closing(self._open(write=True)) as connection, connection:
            # Serialize file replacement with archive writes from other requests.
            connection.execute("BEGIN IMMEDIATE")
            rows = connection.execute(
                """SELECT id, title, exam_date, imported_at, transcript FROM reports
                   WHERE profile=? ORDER BY exam_date DESC, id DESC""", (profile,)
            )
            sections = [heading]
            references = []
            for row in rows:
                reference = f"Z{row['id']}"
                references.append({key: row[key] for key in ("id", "title", "exam_date")} | {"reference": reference})
                title = " ".join(row["title"].splitlines())
                text = "\n".join("> " + line for line in row["transcript"].split("\n"))
                sections.append(f"## [{reference}] {title}\n"
                                f"Datum vyšetření: {row['exam_date'] or 'neuvedeno'}\n"
                                f"Datum uložení: {row['imported_at']}\n\n{text}\n")
            markdown = "\n".join(sections)
            if not target.is_file() or target.read_bytes() != markdown.encode("utf-8"):
                atomic_replace_text_under_external_lock(target, markdown)
            return markdown, references

    def rename(self, profile: str, record_id: int, title: str, expected_title: str) -> bool:
        require_profile(profile)
        title = _clean_title(title)
        if not self.path.is_file():
            return False
        with closing(self._open(write=True)) as connection, connection:
            connection.executescript(_SCHEMA)
            result = connection.execute(
                "UPDATE reports SET title = ? WHERE profile = ? AND id = ? AND title = ?",
                (title, profile, record_id, expected_title),
            )
            if result.rowcount != 1:
                current = connection.execute(
                    "SELECT title FROM reports WHERE profile = ? AND id = ?", (profile, record_id)
                ).fetchone()
                if current is None:
                    return False
                if current["title"] != title:
                    raise ValueError("Název se mezitím změnil. Otevři zprávu znovu.")
        self.advisor_snapshot(profile)
        return True

    def detail(self, profile: str, record_id: int) -> dict | None:
        report = self._get(profile, record_id, original=False)
        if report is not None:
            report["suggested_title"] = suggest_report_title(report["transcript"])
        return report

    def original(self, profile: str, record_id: int) -> dict | None:
        return self._get(profile, record_id, original=True)

    def _get(self, profile: str, record_id: int, *, original: bool) -> dict | None:
        require_profile(profile)
        if not self.path.is_file():
            return None
        columns = "filename, original" if original else "id, title, exam_date, imported_at, transcript, filename"
        with closing(self._open()) as connection:
            row = connection.execute(
                f"SELECT {columns} FROM reports WHERE profile = ? AND id = ?", (profile, record_id),
            ).fetchone()
            return dict(row) if row is not None else None


def _valid_date(value: str) -> bool:
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True
