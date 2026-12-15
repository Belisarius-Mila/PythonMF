"""Manual, digest-bound cleanup of old recovery generations on Falta."""
from __future__ import annotations

from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import shutil
import stat
import subprocess

from app.backup.camino import BACKUP_ROOT, encrypted_target, lock
from app.file_persistence import atomic_create_text, atomic_write_json, exclusive_file_lock


CONFIRMATION = "Potvrzuji globální brzdu: rozumím riziku a chci pokračovat."
DISK = Path("/Volumes/Falta")
RECEIPTS = Path(__file__).resolve().parents[2] / "data/private/backup_retention"
PROJECTS = "snapshots"
SUPPLEMENTS = "camino_snapshots"
MARKERS = {PROJECTS: "backup_manifest.txt", SUPPLEMENTS: "backup_manifest.json"}
STAMP = r"[0-9]{8}_[0-9]{6}"


def _require(ok, reason):
    if not ok:
        raise ValueError(reason)


def _volumes():
    encrypted_target(BACKUP_ROOT)
    mount = BACKUP_ROOT.parent
    images = plistlib.loads(subprocess.check_output(["hdiutil", "info", "-plist"], timeout=15))
    paths = [Path(i["image-path"]).resolve(strict=True) for i in images["images"]
             if any(e.get("mount-point") == str(mount) for e in i["system-entities"])]
    _require(len(paths) == 1 and os.path.ismount(DISK) and paths[0].is_relative_to(DISK)
             and paths[0].stat().st_dev == DISK.stat().st_dev
             and paths[0].name == "SamanthaSecureBackup.sparsebundle", "Unexpected backing disk")
    return [plistlib.loads(subprocess.check_output(
        ["diskutil", "info", "-plist", str(p)], timeout=15))["VolumeUUID"] for p in (mount, DISK)]


def _identity(info, device):
    _require(stat.S_ISDIR(info.st_mode) and info.st_dev == device, "Unsafe directory")
    return [info.st_ino, getattr(info, "st_birthtime", None)]


def _marker(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    _require(stat.S_ISREG(info.st_mode) and info.st_size > 0, "Invalid manifest")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _inventory():
    volumes = _volumes()
    device = BACKUP_ROOT.parent.stat().st_dev
    plan = {"volumes": volumes, "target": _identity(BACKUP_ROOT.lstat(), device), "children": {}}
    for group, marker in MARKERS.items():
        parent = BACKUP_ROOT / group
        plan[group] = _identity(parent.lstat(), device)
        rows = plan["children"][group] = {}
        pattern = STAMP if group == PROJECTS else STAMP + "-[0-9a-f]{8}"
        for item in sorted(parent.iterdir()):
            _require(re.fullmatch(pattern, item.name), "Unexpected snapshot name")
            rows[item.name] = [_identity(item.lstat(), device), _marker(item / marker)]
    return plan


def _digest(plan):
    return hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()


def _selection(plan):
    keep, remove, incomplete = {}, [], []
    for group in MARKERS:
        rows = plan["children"][group]
        complete = sorted(name for name, (_, proof) in rows.items() if proof)
        _require(len(complete) >= 2, "Two complete backups required in each group")
        keep[group] = complete[-2:]
        for name in sorted(rows):
            if name in keep[group]:
                continue
            _require(name < keep[group][0], "Cannot remove a newer unfinished backup")
            if not rows[name][1]:
                _require(group == PROJECTS, "Incomplete supplement")
                incomplete.append(name)
            remove.append((group, name))
    return keep, remove, incomplete


def _check_kept(plan, keep):
    for group, names in keep.items():
        for name in names:
            path = BACKUP_ROOT / group / name
            expected, proof = plan["children"][group][name]
            _require(_identity(path.lstat(), BACKUP_ROOT.stat().st_dev) == expected
                     and _marker(path / MARKERS[group]) == proof, "Protected backup changed")
            if group == PROJECTS:
                lines = (path / MARKERS[group]).read_text().splitlines()
                refs = [row.split(": ", 1)[1] for row in lines if row.startswith("Camino supplement: ")]
                _require("Profile: recovery" in lines and len(refs) == 1
                         and refs[0] in (*keep[SUPPLEMENTS], "not_requested"), "Unprotected reference")
                for sub in ("PythonMF", "codex_home"):
                    _identity((path / sub).lstat(), path.stat().st_dev)
            else:
                _require(json.loads((path / MARKERS[group]).read_text()).get("files"),
                         "Empty supplement")


def preview():
    plan = _inventory()
    keep, remove, incomplete = _selection(plan)
    _check_kept(plan, keep)
    return {"fingerprint": _digest(plan), "keep": keep, "remove": remove, "incomplete": incomplete}


@contextmanager
def _directory(name, device, *, parent=None, expected=None):
    fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    try:
        actual = _identity(os.fstat(fd), device)
        _require(expected is None or actual == expected, "Directory identity changed")
        yield fd
    finally:
        os.close(fd)


def _empty(fd, device):
    # Work relative to the opened directory. Never follow a symlink, traverse a
    # different filesystem, chmod a shared inode, or overwrite file contents.
    with os.scandir(fd) as entries:
        names = [(e.name, e.is_dir(follow_symlinks=False)) for e in entries]
    for name, directory in names:
        if directory:
            with _directory(name, device, parent=fd) as child:
                _empty(child, device)
            os.rmdir(name, dir_fd=fd)
        else:
            os.unlink(name, dir_fd=fd)


def _remove_one(plan, group, name):
    device = BACKUP_ROOT.parent.stat().st_dev
    expected, proof = plan["children"][group][name]
    with _directory(BACKUP_ROOT, device, expected=plan["target"]) as root:
        with _directory(group, device, parent=root, expected=plan[group]) as parent:
            with _directory(name, device, parent=parent, expected=expected) as child:
                # Interrupted deletion must not be offered as a completed backup.
                if proof:
                    os.unlink(MARKERS[group], dir_fd=child)
                _empty(child, device)
            _require(_identity(os.stat(name, dir_fd=parent, follow_symlinks=False), device)
                     == expected, "Snapshot replaced during cleanup")
            os.rmdir(name, dir_fd=parent)


def _free():
    return {"volume": shutil.disk_usage(BACKUP_ROOT).free, "disk": shutil.disk_usage(DISK).free}


def prune(*, confirmation: str, fingerprint: str, incomplete: tuple[str, ...] = ()):
    """Apply one reviewed inventory. A partial directory requires fresh review."""
    _require(confirmation == CONFIRMATION and re.fullmatch("[a-f0-9]{64}", fingerprint),
             "Exact confirmation and inventory fingerprint required")
    job = RECEIPTS / fingerprint
    state_path = job / "state.json"
    with exclusive_file_lock(RECEIPTS / "cleanup", timeout=0):
        if state_path.exists():
            saved = json.loads(state_path.read_text())
            _require(saved["state"] == "completed", "Interrupted cleanup requires inspection")
            return saved
        plan = _inventory()
        _require(_digest(plan) == fingerprint, "Inventory changed since review")
        keep, remove, missing = _selection(plan)
        _require(tuple(missing) == incomplete, "Unconfirmed incomplete backup")
        _check_kept(plan, keep)
        job.mkdir(mode=0o700, exist_ok=False)
        atomic_create_text(job / "plan.json", json.dumps(plan, sort_keys=True))
        state = {"state": "running", "keep": keep, "done": [], "before": _free()}
        atomic_write_json(state_path, state)
        try:
            with lock(BACKUP_ROOT / ".camino-backup.lock"):
                for group, name in remove:
                    _require(_volumes() == plan["volumes"], "Volume replaced")
                    _check_kept(plan, keep)
                    for kind in MARKERS:
                        names = {p.name for p in (BACKUP_ROOT / kind).iterdir()}
                        _require(names == set(plan["children"][kind]), "Snapshot list changed")
                    path = BACKUP_ROOT / group / name
                    _require(_marker(path / MARKERS[group]) == plan["children"][group][name][1],
                             "Manifest changed")
                    state["current"] = [group, name]
                    atomic_write_json(state_path, state)
                    _remove_one(plan, group, name)
                    _require(not os.path.lexists(path), "Removal incomplete")
                    del plan["children"][group][name]
                    state["done"].append(state.pop("current"))
                    atomic_write_json(state_path, state)
                _require(_inventory() == plan, "Final inventory mismatch")
                _check_kept(plan, keep)
                state.update(state="completed", after=_free())
        except Exception as error:
            state.update(state="attention", error=type(error).__name__)
            atomic_write_json(state_path, state)
            raise
        atomic_write_json(state_path, state)
        return state
