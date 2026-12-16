"""Additional WhatsApp attachment formats. No path or file content from the caller."""
import io
import json
from pathlib import Path
import shutil
import subprocess
import zipfile

from app.personal_connector import ConnectorError

EXTENSIONS = {"video": {".mp4", ".mov", ".m4v"},
              "document": {".pdf", ".txt", ".docx", ".xlsx", ".pptx"}}


def grant(config, directory, kind, generation):
    item = config.get("wa_send", {}).get("directories", {}).get(directory, {})
    if not (config["enabled"] and item.get("generation") == generation and kind in item.get("allow", [])):
        raise ConnectorError("FILES_DISABLED", "Nejprve v Cockpitu povol daný typ souborů v této složce.")
    return item["epoch"]


def check(source, name, kind):
    suffix = Path(name).suffix.lower()
    if suffix not in EXTENSIONS[kind]:
        raise ConnectorError("INVALID_FILE", "Nepovolený formát přílohy.")
    try:
        if kind == "video":
            # Use only the already opened file descriptor. Disallow network protocols and external data references.
            probe = shutil.which("ffprobe", path="/usr/local/bin:/opt/homebrew/bin:/usr/bin")
            if not probe:
                raise ConnectorError("UNAVAILABLE", "Ověření videa není dostupné.")
            result = subprocess.run([probe, "-v", "error", "-protocol_whitelist", "file",
                "-f", "mov", "-enable_drefs", "0", "-select_streams", "v:0", "-show_entries",
                "stream=codec_type,width,height,duration,nb_frames:stream_disposition=attached_pic",
                "-of", "json", "/dev/fd/" + str(source.fileno())],
                pass_fds=(source.fileno(),), stdin=subprocess.DEVNULL, capture_output=True, timeout=6)
            stream = json.loads(result.stdout)["streams"][0]
            valid = (result.returncode == 0 and stream["codec_type"] == "video"
                     and not stream["disposition"]["attached_pic"] and stream["width"] > 0
                     and stream["height"] > 0 and float(stream["duration"]) > 0)
        elif suffix == ".pdf":
            valid = source.read(5) == b"%PDF-"
            source.seek(max(0, source.seek(0, 2) - 1024))
            valid = valid and b"%%EOF" in source.read()
        elif suffix == ".txt":
            data = source.read()
            valid = bool(data) and b"\0" not in data and bool(data.decode("utf-8-sig"))
        else:
            part = {".docx": "word/document.xml", ".xlsx": "xl/workbook.xml", ".pptx": "ppt/presentation.xml"}[suffix]
            with zipfile.ZipFile(source) as archive:
                files = archive.namelist()
                valid = (len(files) <= 5000 and len(files) == len(set(files)) and part in files
                         and "[Content_Types].xml" in files and not any(
                             f.lower().endswith("vbaproject.bin") or f.startswith("/") or ".." in f.split("/")
                             for f in files))
    except (OSError, ValueError, TypeError, KeyError, IndexError, subprocess.TimeoutExpired, zipfile.BadZipFile):
        valid = False
    if not valid:
        raise ConnectorError("INVALID_FILE", "Obsah neodpovídá povolenému typu souboru.")
