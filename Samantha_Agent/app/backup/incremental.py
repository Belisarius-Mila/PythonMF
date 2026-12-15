from __future__ import annotations

import argparse
import fnmatch
import hashlib
import os
import shutil
import stat
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Iterable

from app.backup.activity_state import record_backup_completed
from app.backup.directory_index import FileInfo, directory_index
from app.backup.reuse import clone_file, read_index, saved_key, source_key, write_index
from app.file_persistence import atomic_create_text, atomic_write_text


SAMANTHA_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = SAMANTHA_DIR.parent
DEFAULT_BACKUP_ROOT = Path("/Volumes/SamanthaSecureBackup/SamanthaBackups")
ALWAYS_FILTER = SAMANTHA_DIR / "scripts" / "backup_rsync_filter_always.rules"
SENSITIVE_FILTER = SAMANTHA_DIR / "scripts" / "backup_rsync_filter_sensitive.rules"
RECOVERY_GUIDE = SAMANTHA_DIR / "RECOVERY_FROM_BACKUP.md"
COPY_CHUNK_SIZE = 1024 * 1024
BULK_MIN_FILES = 16


@dataclass(frozen=True)
class BackupPlan:
    source_root: Path
    backup_root: Path
    snapshot_dir: Path
    pythonmf_dest: Path
    codex_dest: Path
    previous_snapshot: Path | None
    profile: str
    dry_run: bool


@dataclass
class BackupStats:
    dirs_seen: int = 0
    files_seen: int = 0
    files_copied: int = 0
    files_linked: int = 0
    files_skipped: int = 0
    symlinks_copied: int = 0
    bytes_copied: int = 0
    allow_clones: bool = True
    files_cloned: int = 0
    candidates: int = 0
    index_hits: int = 0
    comparisons: int = 0
    preview_bulk_files: int = 0
    bulk_files: int = 0
    bulk_verified: int = 0
    previous_stats: int = 0
    previous: dict[bytes, bytes] = field(default_factory=dict)
    identities: bytearray = field(default_factory=bytearray)
    seconds: dict[str, float] = field(default_factory=dict)

    def elapsed(self, name: str, started: float) -> None:
        self.seconds[name] = self.seconds.get(name, 0.0) + (time.perf_counter() - started)


class FilterRules:
    def __init__(self, patterns: Iterable[str]) -> None:
        self.patterns = [pattern for pattern in patterns if pattern]
        self.components = {}
        self.paths = {}
        for directory in (False, True):
            active = [p.rstrip("/") for p in self.patterns if directory or not p.endswith("/")]
            self.paths[directory] = tuple(p for p in active if "/" in p)
            names = [p for p in active if "/" not in p]
            wildcard = tuple(p for p in names if any(c in p for c in "*?["))
            self.components[directory] = (set(names).difference(wildcard), wildcard)

    @classmethod
    def from_files(cls, paths: Iterable[Path]) -> "FilterRules":
        patterns: list[str] = []
        for path in paths:
            with path.open("r", encoding="utf-8") as handle:
                for line in handle:
                    value = line.strip()
                    if not value or value.startswith("#"):
                        continue
                    patterns.append(value)
        return cls(patterns)

    def is_excluded(self, relative_path: Path, is_dir: bool, *, parent_checked: bool = False) -> bool:
        # A top-down walk already pruned every excluded parent directory.
        exact, globs = self.components[is_dir]
        for name in ((relative_path.name,) if parent_checked else relative_path.parts):
            if name in exact or any(fnmatch.fnmatchcase(name, pattern) for pattern in globs):
                return True
        if self.paths[is_dir]:
            path = relative_path.as_posix()
            return any(path == p or path.startswith(p + "/") for p in self.paths[is_dir])
        return False


def run_backup(
    *,
    mode: str,
    profile: str,
    backup_root: Path,
    source_root: Path = PROJECT_ROOT,
    timestamp: str | None = None,
    progress_every: int = 5000,
    use_clones: bool = True,
    include_camino: bool = False,
) -> str:
    started = time.perf_counter()
    if mode not in {"dry-run", "execute"}:
        raise ValueError("mode musi byt dry-run nebo execute")
    if profile not in {"safe", "recovery"}:
        raise ValueError("profile musi byt safe nebo recovery")
    if type(include_camino) is not bool or (include_camino and profile != "recovery"):
        raise ValueError("The live Camino supplement requires explicit selection and recovery mode")
    if not source_root.exists():
        raise ValueError(f"Source neexistuje: {source_root}")
    if profile == "recovery" and mode == "execute" and not _is_secure_recovery_target(backup_root):
        raise ValueError("Recovery execute smi bezet jen do /Volumes/SamanthaSecureBackup/SamanthaBackups")

    backup_root = backup_root.expanduser()
    stamp = timestamp or datetime.now().strftime("%Y%m%d_%H%M%S")
    if stamp in (".", "..") or Path(stamp).name != stamp:
        raise ValueError("Invalid snapshot name")
    if profile == "recovery" and mode == "execute":
        from app.backup.camino import encrypted_target
        encrypted_target(backup_root)
        target_device = backup_root.parent.stat().st_dev
    snapshots = backup_root / "snapshots"
    if snapshots.is_symlink():
        raise ValueError("Unsafe snapshots directory")
    snapshot_dir = snapshots / stamp
    plan = BackupPlan(
        source_root=source_root,
        backup_root=backup_root,
        snapshot_dir=snapshot_dir,
        pythonmf_dest=snapshot_dir / "PythonMF",
        codex_dest=snapshot_dir / "codex_home",
        previous_snapshot=_latest_completed_snapshot(backup_root),
        profile=profile,
        dry_run=mode == "dry-run",
    )

    filter_files = [ALWAYS_FILTER]
    if profile == "safe":
        filter_files.append(SENSITIVE_FILTER)
    rules = FilterRules.from_files(filter_files)

    stats = BackupStats(
        previous=read_index(plan.previous_snapshot),
        allow_clones=use_clones and backup_root == backup_root.resolve(),
    )
    stats.elapsed("preflight_index", started)
    lines = [
        "Samantha Python backup",
        f"Mode: {mode}",
        f"Profile: {profile}",
        f"Source: {source_root}",
        f"Target: {plan.pythonmf_dest}",
        f"Previous snapshot: {plan.previous_snapshot or 'none'}",
        "",
    ]

    if not plan.dry_run:
        snapshot_dir.mkdir(mode=0o700, parents=True, exist_ok=False)
        plan.pythonmf_dest.mkdir()
        plan.codex_dest.mkdir()

    if plan.dry_run and stats.previous:
        lines.append("Preview uses source identities only. Execute always checks saved files.")
    phase = time.perf_counter()
    _copy_tree(
        source_root,
        plan.pythonmf_dest,
        previous_root=(plan.previous_snapshot / "PythonMF" if plan.previous_snapshot else None),
        rules=rules,
        stats=stats,
        dry_run=plan.dry_run,
        progress_every=progress_every,
    )
    stats.elapsed("pythonmf", phase)
    phase = time.perf_counter()
    _copy_codex_home(plan=plan, rules=rules, stats=stats, progress_every=progress_every)
    stats.elapsed("codex", phase)
    if stats.files_skipped and not plan.dry_run:
        raise OSError(f"Incomplete backup: {stats.files_skipped} unreadable entries")

    camino = None
    if profile == "recovery" and not include_camino:
        camino = {"state": "not_requested"}
        lines.append("Camino backup: not_requested (bez ziveho archivu Camina)")
    if include_camino:
        from app.backup.camino import backup_camino
        phase = time.perf_counter()
        camino = backup_camino(backup_root=backup_root, mode=mode, use_clones=use_clones)
        stats.elapsed("camino", phase)
        for key in ("files", "bytes", "media_reused", "media_bytes_reused", "files_copied", "bytes_copied"):
            if key in camino:
                lines.append(f"Camino {key}: {camino[key]}")
        lines.extend(f"Camino seconds {k}: {v:.4f}" for k, v in camino.get("timings", {}).items())
        lines.append("Camino backup: " + str(camino.get("snapshot_id") or camino["state"]))

    if plan.dry_run:
        stats.elapsed("total", started)
        lines.extend(_format_stats(stats))
        lines.append("")
        lines.append("Dry-run hotov. Nic nebylo zkopirovano.")
        return "\n".join(lines)

    phase = time.perf_counter()
    if profile == "recovery":
        encrypted_target(backup_root)
        if backup_root.stat().st_dev != target_device:
            raise ValueError("Backup volume changed during copy")
    index_line = write_index(snapshot_dir, stats.identities)
    _write_manifest(plan, rules, camino=camino, index_line=index_line)
    record_backup_completed(target=str(plan.pythonmf_dest), mode=profile)
    state_path = SAMANTHA_DIR / "data" / "backup" / "activity_state.json"
    if state_path.exists():
        backup_state_path = plan.pythonmf_dest / "Samantha_Agent" / "data" / "backup" / "activity_state.json"
        backup_state_path.parent.mkdir(parents=True, exist_ok=True)
        # The initial copy may share this inode with older snapshots.
        atomic_write_text(backup_state_path, state_path.read_text(encoding="utf-8"))
        shutil.copystat(state_path, backup_state_path, follow_symlinks=False)

    stats.elapsed("finalize", phase)
    stats.elapsed("total", started)
    lines.extend(_format_stats(stats))
    lines.append("")
    lines.append("Ostra zaloha hotova.")
    lines.append(f"Manifest: {plan.snapshot_dir / 'backup_manifest.txt'}")
    return "\n".join(lines)


def _copy_tree(
    source_root: Path,
    dest_root: Path,
    *,
    previous_root: Path | None,
    rules: FilterRules,
    stats: BackupStats,
    dry_run: bool,
    progress_every: int,
) -> None:
    def fail_walk(error: OSError) -> None:
        raise error

    # Only use previous directories reached through real directories, never
    # through an old symlink. No repeated mkdir/stat of the parent per file.
    if dry_run and stats.previous:
        previous_root = None  # The preview needs no external per-directory lookups.
    previous_dirs = set()
    started = time.perf_counter()
    for current_root, dir_names, file_names in os.walk(
        source_root, topdown=True, followlinks=False, onerror=fail_walk
    ):
        stats.elapsed("walk", started)
        started = time.perf_counter()
        current = Path(current_root)
        relative_dir = current.relative_to(source_root)
        stats.dirs_seen += 1
        dir_names[:] = [name for name in dir_names
                        if not rules.is_excluded(relative_dir / name, True, parent_checked=True)]
        kept = [name for name in file_names
                if not rules.is_excluded(relative_dir / name, False, parent_checked=True)]
        stats.elapsed("filters", started)
        started = time.perf_counter()
        target_dir = dest_root / relative_dir
        if not dry_run:
            target_dir.mkdir(parents=True, exist_ok=True)
        previous_dir = None
        if previous_root and (not relative_dir.parts or relative_dir.parent in previous_dirs):
            candidate = previous_root / relative_dir
            try:
                if stat.S_ISDIR(candidate.lstat().st_mode):
                    previous_dir = candidate
                    previous_dirs.add(relative_dir)
            except FileNotFoundError:
                pass
        stats.elapsed("directories", started)
        preview = {}
        if dry_run and len(kept) >= BULK_MIN_FILES:
            started = time.perf_counter()
            preview = directory_index(current)
            stats.elapsed("source_bulk", started)
        prior = {}
        checks = {}
        if (previous_dir and len(kept) >= BULK_MIN_FILES
                and (dry_run or (stats.previous and stats.allow_clones))):
            started = time.perf_counter()
            prior = directory_index(previous_dir)
            stats.elapsed("previous_bulk", started)
        for file_name in kept:
            previous_path = previous_dir / file_name if previous_dir else None
            check = _copy_one(current / file_name, target_dir / file_name, previous_path=previous_path,
                              prior=prior.get(file_name), preview=preview.get(file_name),
                              stats=stats, dry_run=dry_run)
            if check is not None:
                checks[file_name] = check
            if progress_every > 0 and stats.files_seen % progress_every == 0:
                print(f"progress files={stats.files_seen} copied={stats.files_copied} "
                      f"linked={stats.files_linked} cloned={stats.files_cloned} "
                      f"candidates={stats.candidates}", flush=True)
        if checks:
            assert previous_dir is not None
            started = time.perf_counter()
            after = directory_index(previous_dir)
            for name, before in checks.items():
                actual = after.get(name)
                if actual is None:
                    stats.previous_stats += 1
                    if saved_key((previous_dir / name).lstat()) != saved_key(before):
                        raise OSError("Previous file changed during cloning")
                elif actual != before:
                    raise OSError("Previous file changed during cloning")
                stats.bulk_verified += 1
            stats.elapsed("previous_bulk_verify", started)
        started = time.perf_counter()
    stats.elapsed("walk", started)


def _same_contents(source: Path, previous: Path) -> bool:
    with source.open("rb") as left, previous.open("rb") as right:
        return hashlib.file_digest(left, "sha256").digest() == hashlib.file_digest(right, "sha256").digest()


def _copy_one(
    source_path: Path,
    target_path: Path,
    *,
    previous_path: Path | None,
    stats: BackupStats,
    dry_run: bool,
    prior: FileInfo | None = None,
    preview: FileInfo | None = None,
) -> FileInfo | None:
    """Return a batched clone's original identity for the directory recheck."""
    stats.files_seen += 1
    started = time.perf_counter()
    if dry_run and preview is not None:
        info = preview
        stats.preview_bulk_files += 1
    else:
        try:
            info = source_path.lstat()
        except OSError:
            stats.files_skipped += 1
            return
    if stat.S_ISLNK(info.st_mode):
        stats.symlinks_copied += 1
        if not dry_run:
            target_path.symlink_to(os.readlink(source_path))
        stats.elapsed("symlinks", started)
        return
    if not stat.S_ISREG(info.st_mode):
        raise ValueError("Unsupported backup source file type")
    stats.elapsed("source_metadata", started)
    key = source_key(source_path, info) if stats.previous or not dry_run else None
    if dry_run and stats.previous:
        # A forecast only. A stale or missing destination cannot authorize reuse.
        if key in stats.previous:
            stats.candidates += 1
            stats.index_hits += 1
        else:
            stats.files_copied += 1
            stats.bytes_copied += info.st_size
        return

    started = time.perf_counter()
    # Only an exact index hit may authorize a clone from bulk metadata.
    # Byte comparisons and links always get an individual lookup.
    if prior is not None and not dry_run and stats.previous.get(key) != saved_key(prior):
        prior = None
    old = prior
    if prior is not None:
        stats.bulk_files += 1
    elif previous_path is not None:
        stats.previous_stats += 1
        try:
            old = previous_path.lstat()
        except FileNotFoundError:
            pass
    candidate = (old is not None and stat.S_ISREG(old.st_mode)
                 and info.st_size == old.st_size and info.st_mode == old.st_mode
                 and info.st_mtime_ns // 10**9 == old.st_mtime_ns // 10**9)
    stats.elapsed("previous_metadata", started)
    if dry_run:
        if candidate:
            stats.candidates += 1
        else:
            stats.files_copied += 1
            stats.bytes_copied += info.st_size
        return

    assert key is not None
    reused = False
    recheck = None
    if candidate:
        assert previous_path is not None and old is not None
        started = time.perf_counter()
        indexed = prior is not None or stats.previous.get(key) == saved_key(old)
        if indexed:
            stats.index_hits += 1
        else:
            stats.comparisons += 1
        same = indexed or _same_contents(source_path, previous_path)
        stats.elapsed("compare", started)
        if same:
            started = time.perf_counter()
            if stats.allow_clones and indexed and clone_file(previous_path, target_path):
                stats.files_cloned += 1
                reused = True
                recheck = prior
                stats.elapsed("clone", started)
            else:
                if prior is not None:
                    stats.previous_stats += 1
                    if saved_key(previous_path.lstat()) != saved_key(prior):
                        raise OSError("Previous file changed before linking")
                try:
                    os.link(previous_path, target_path, follow_symlinks=False)
                except OSError:
                    # An exclusive copy below cannot overwrite an existing inode.
                    pass
                else:
                    stats.files_linked += 1
                    reused = True
                stats.elapsed("link", started)

    if not reused:
        started = time.perf_counter()
        _copy_file_chunked(source_path, target_path)
        shutil.copystat(source_path, target_path, follow_symlinks=False)
        stats.files_copied += 1
        stats.bytes_copied += info.st_size
        stats.elapsed("copy", started)
    started = time.perf_counter()
    saved = target_path.lstat()
    if not stat.S_ISREG(saved.st_mode) or saved.st_size != info.st_size:
        raise OSError("Backup entry changed size or type")
    stats.identities.extend(key)
    stats.identities.extend(saved_key(saved))
    stats.elapsed("index", started)
    return recheck


def _copy_file_chunked(source_path: Path, target_path: Path) -> None:
    with source_path.open("rb") as source, target_path.open("xb") as target:
        shutil.copyfileobj(source, target, COPY_CHUNK_SIZE)


def _copy_codex_home(*, plan: BackupPlan, rules: FilterRules, stats: BackupStats, progress_every: int) -> None:
    codex_home = Path.home() / ".codex"
    if not codex_home.exists():
        return
    previous_root = plan.previous_snapshot / "codex_home" if plan.previous_snapshot else None
    if plan.dry_run and stats.previous:
        previous_root = None
    if previous_root and previous_root.is_symlink():
        previous_root = None
    files = [codex_home / "config.toml"]
    if plan.profile == "recovery":
        files.extend([codex_home / "history.jsonl"])
        sessions = codex_home / "sessions"
        if sessions.exists():
            _copy_tree(
                sessions,
                plan.codex_dest / "sessions",
                previous_root=(previous_root / "sessions" if previous_root else None),
                rules=rules,
                stats=stats,
                dry_run=plan.dry_run,
                progress_every=progress_every,
            )
    for source_path in files:
        if source_path.exists():
            _copy_one(
                source_path,
                plan.codex_dest / source_path.name,
                previous_path=(previous_root / source_path.name if previous_root else None),
                stats=stats,
                dry_run=plan.dry_run,
            )


def _latest_completed_snapshot(backup_root: Path) -> Path | None:
    snapshots_dir = backup_root / "snapshots"
    if not snapshots_dir.exists():
        return None
    candidates = sorted((path for path in snapshots_dir.iterdir() if path.is_dir()), reverse=True)
    for candidate in candidates:
        marker = candidate / "backup_manifest.txt"
        if not candidate.is_symlink() and not marker.is_symlink() and marker.is_file():
            return candidate
    return None


def _write_manifest(plan: BackupPlan, rules: FilterRules, *, index_line: str, camino: dict | None = None) -> None:
    recovery_copy = plan.snapshot_dir / "READ_ME_FIRST_RECOVERY.md"
    if RECOVERY_GUIDE.exists():
        _copy_file_chunked(RECOVERY_GUIDE, recovery_copy)
        shutil.copystat(RECOVERY_GUIDE, recovery_copy, follow_symlinks=False)
    manifest = plan.snapshot_dir / "backup_manifest.txt"
    atomic_create_text(
        manifest,
        "\n".join(
            [
                f"Created at: {datetime.now().isoformat(timespec='seconds')}",
                "Tool: python incremental backup",
                f"Profile: {plan.profile}",
                f"Source: {plan.source_root}",
                f"Target: {plan.pythonmf_dest}",
                f"Codex target: {plan.codex_dest}",
                f"Previous snapshot: {plan.previous_snapshot or 'none'}",
                "Camino supplement: " + str((camino or {}).get("snapshot_id") or
                                           (camino or {}).get("state") or "not_in_safe_profile"),
                "",
                index_line,
                "Filters:",
                *rules.patterns,
                "",
            ]
        ),
        encoding="utf-8",
    )


def _format_stats(stats: BackupStats) -> list[str]:
    return [
        "Summary:",
        f"- dirs seen: {stats.dirs_seen}",
        f"- files seen: {stats.files_seen}",
        f"- files copied: {stats.files_copied}",
        f"- files hard-linked: {stats.files_linked}",
        f"- files cloned: {stats.files_cloned}",
        f"- preview reuse candidates (metadata only): {stats.candidates}",
        f"- index hits: {stats.index_hits}",
        f"- preview source files read in batches: {stats.preview_bulk_files}",
        f"- previous files read in batches: {stats.bulk_files}",
        f"- clones rechecked after batch: {stats.bulk_verified}",
        f"- individual previous file lookups: {stats.previous_stats}",
        f"- SHA-256 comparisons: {stats.comparisons}",
        f"- files skipped: {stats.files_skipped}",
        f"- symlinks copied: {stats.symlinks_copied}",
        f"- bytes copied: {stats.bytes_copied}",
        *(f"- seconds {key}: {value:.4f}" for key, value in stats.seconds.items()),
    ]


def _is_secure_recovery_target(backup_root: Path) -> bool:
    text = str(backup_root.expanduser())
    return text == str(DEFAULT_BACKUP_ROOT) or text.startswith(str(DEFAULT_BACKUP_ROOT) + "/")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="PythonMF/Samantha incremental backup without rsync mmap.",
                                     allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Preview only, do not write files.")
    mode.add_argument("--execute", action="store_true", help="Write a real snapshot.")
    parser.add_argument("--profile", choices=["safe", "recovery"], default="safe")
    parser.add_argument("--target", default=str(DEFAULT_BACKUP_ROOT))
    parser.add_argument("--source", default=str(PROJECT_ROOT))
    parser.add_argument("--timestamp", default="")
    parser.add_argument("--progress-every", type=int, default=5000)
    parser.add_argument("--include-camino", action="store_true",
                        help="Explicitly include the live Camino archive in recovery (pauses its service on execute).")
    parser.add_argument("--no-clones", action="store_true",
                        help="Use project hard links and full Camino media copies instead of APFS clones.")
    args = parser.parse_args(argv)

    selected_mode = "execute" if args.execute else "dry-run"
    try:
        output = run_backup(
            mode=selected_mode,
            profile=args.profile,
            backup_root=Path(args.target),
            source_root=Path(args.source),
            timestamp=args.timestamp or None,
            progress_every=args.progress_every,
            use_clones=not args.no_clones,
            include_camino=args.include_camino,
        )
    except Exception as exc:
        print(f"Chyba: {exc}", file=sys.stderr)
        return 1
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
