"""Frozen, explicit file locations for interactive Human–Adam sessions.

These locations complement the code workspace and private domain backends.
They never grant Git operations or modify the operating system's permissions.
Read locations describe authorized inputs, not an OS read-isolation claim.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from app.codex_appserver import AppServerError

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config/human_adam_file_access.json"


class FileAccessDenied(AppServerError):
    """A requested file operation is outside the declared session locations."""


@dataclass(frozen=True)
class LocalFileAccess:
    read_roots: tuple[Path, ...]
    write_roots: tuple[Path, ...]

    def bound_to(self, sandbox_policy: dict) -> LocalFileAccess:
        """Never advertise writes missing from the actual thread policy."""
        actual = {Path(p).resolve() for p in sandbox_policy.get("writableRoots", ())}
        writes = self.write_roots if sandbox_policy.get("type") == "workspaceWrite" else ()
        return LocalFileAccess(self.read_roots, tuple(p for p in writes if p in actual))

    def require(self, path: Path, *, operation: str = "read") -> Path:
        if operation not in {"read", "write"}:
            raise FileAccessDenied("Tato souborová operace není povolená.")
        target = Path(path).expanduser().resolve()
        roots = self.read_roots if operation == "read" else self.write_roots
        if not any(target != root and root in target.parents for root in roots):
            label = "čtení" if operation == "read" else "zápisu"
            raise FileAccessDenied(f"Chybí oprávnění ke {label} v této složce; použij povolené umístění.")
        if any(part in {".git", ".ssh", ".codex"} or part.startswith(".env") for part in target.parts):
            raise FileAccessDenied("Běžné souborové oprávnění nezahrnuje tajemství ani Git metadata.")
        if operation == "write" and target.exists() and target.stat().st_nlink > 1:
            raise FileAccessDenied("Soubor má další pevný odkaz; běžná úprava by mohla změnit cizí data.")
        return target

    def public_status(self) -> dict:
        return {"read_locations": [p.name for p in self.read_roots],
                "write_locations": [p.name for p in self.write_roots],
                "explicit_request_required": True, "workspace_write_independent": True}

    def control_lines(self) -> list[str]:
        return [
            "local_file_access=explicit_user_request",
            "local_file_read_roots=" + json.dumps([str(p) for p in self.read_roots], ensure_ascii=False),
            "local_file_write_roots=" + json.dumps([str(p) for p in self.write_roots], ensure_ascii=False),
            "rule=Local file reads and explicitly requested output creation or one non-destructive "
            "document edit in local_file_write_roots do not require workspace writable=true. "
            "Before using a path, call LocalFileAccess.require from app.communication.human_adam_file_access "
            "with the session policy. Resolve symlinks. Never edit workspace code, Git or settings "
            "through this exception. Do not overwrite unknown existing output. Deletion, bulk changes, "
            "secrets, external sends and system changes keep their existing confirmation rules. "
            "Never copy private input into Git, logs, handoff or TVBCP. "
            "If a location is absent, name the missing permission instead of retrying the same denied operation.",
        ]

    def developer_instructions(self) -> str:
        return " Výjimka pro osobní podklady a výstupy je určena aktuálním local_file_access " \
            "v DEVELOPMENT_CONTROL. Platí i bez zahájení vývoje, pouze na jasný pokyn Míly. " \
            "Nemění práva ke kódu, Gitu, systémovému nastavení ani k soukromým backendům."


def load_file_access(*, project_root: Path, home: Path | None = None,
                     config_path: Path = CONFIG_PATH, writable: bool = True) -> LocalFileAccess:
    """Validate locations without creating directories or reading their contents."""
    home = (home or Path.home()).resolve()
    protected = tuple(p.resolve() for p in (
        Path(project_root).resolve().parent, home / ".codex", home / ".ssh",
        home / ".config", home / "Library/Keychains",
    ))
    try:
        data = json.loads(Path(config_path).read_text(encoding="utf-8"))
        if not isinstance(data, dict) or data.get("schema_version") != 1 or set(data) != {"schema_version", "read_roots", "write_roots"}:
            raise ValueError("schema")
        def locations(key: str) -> tuple[Path, ...]:
            values = data[key]
            if not isinstance(values, list) or len(values) > 20:
                raise ValueError("locations")
            result = []
            for value in values:
                if not isinstance(value, str) or not value or any(c in value for c in "\n\r\0"):
                    raise ValueError("path")
                raw = home / value[2:] if value.startswith("~/") else Path(value)
                if not raw.is_absolute():
                    raise ValueError("absolute path")
                root = raw.resolve()
                if root in {home, Path('/')} or any(root == p or root in p.parents or p in root.parents for p in protected):
                    raise ValueError("protected path")
                if root.exists() and not root.is_dir():
                    raise ValueError("directory")
                if root not in result:
                    result.append(root)
            return tuple(result)
        reads, writes = locations("read_roots"), locations("write_roots")
        if any(p not in reads for p in writes):
            raise ValueError("write outside read locations")
        return LocalFileAccess(reads, writes if writable else ())
    except (OSError, ValueError, TypeError, KeyError) as exc:
        raise FileAccessDenied("Konfigurace souborových oprávnění není platná; přístup nebyl rozšířen.") from exc


@lru_cache(maxsize=128)
def interactive_file_access(project_root: Path, *, writable: bool = True) -> LocalFileAccess:
    """Freeze the grant for this server lifetime; never change an active turn."""
    return load_file_access(project_root=project_root, writable=writable)
