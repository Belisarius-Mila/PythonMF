"""Optional APFS clones and a disposable, snapshot-local file identity index."""
from __future__ import annotations

import ctypes
import errno
import hashlib
import os
from pathlib import Path
import stat
import sys

from app.backup.directory_index import FileInfo
from app.file_persistence import atomic_create_bytes


def _clonefile():
    if sys.platform == "darwin":
        function = getattr(ctypes.CDLL(None, use_errno=True), "clonefile", None)
        if function is not None:
            function.argtypes = (ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint32)
            function.restype = ctypes.c_int
            return function
    return None


_CLONEFILE = _clonefile()
_CLONE_NOFOLLOW_ANY = 0x0008
_INDEX = "file-identities-v1.bin"
_INDEX_HEADER = "File identities SHA-256: "
_WIDTH = hashlib.sha256().digest_size


def clone_file(previous: Path, destination: Path) -> bool:
    """Create an independent file on the same APFS volume, never overwrite."""
    if _CLONEFILE is None:
        return False
    if _CLONEFILE(os.fsencode(previous), os.fsencode(destination), _CLONE_NOFOLLOW_ANY) == 0:
        return True
    error = ctypes.get_errno()
    if error in (errno.ENOSYS, errno.ENOTSUP, errno.EOPNOTSUPP, errno.EXDEV, errno.EINVAL):
        return False
    raise OSError(error, os.strerror(error))


def _identity(info: os.stat_result | FileInfo) -> tuple[int, ...]:
    return info.st_ino, info.st_size, info.st_mode, info.st_mtime_ns, info.st_ctime_ns


def source_key(source: Path, info: os.stat_result | FileInfo) -> bytes:
    key = info.st_dev, _identity(info)
    return hashlib.sha256(os.fsencode(source) + b"\0" + repr(key).encode("ascii")).digest()


def saved_key(saved: os.stat_result | FileInfo) -> bytes:
    # A remounted image may have a different device number. A link changes
    # ctime, so record the target identity AFTER creating the link.
    return hashlib.sha256(repr(_identity(saved)).encode("ascii")).digest()


def read_index(snapshot: Path | None) -> dict[bytes, bytes]:
    """Legacy, incomplete or damaged cache means compare the actual bytes."""
    if snapshot is None:
        return {}
    try:
        index = snapshot / _INDEX
        info = index.lstat()
        if (not stat.S_ISREG(info.st_mode) or info.st_size % (2 * _WIDTH)
                or info.st_size > 64 * 1024**2):
            return {}
        manifest = (snapshot / "backup_manifest.txt").read_text(encoding="utf-8")
        data = index.read_bytes()
        if _INDEX_HEADER + hashlib.sha256(data).hexdigest() not in manifest.splitlines():
            return {}
        return {data[i:i + _WIDTH]: data[i + _WIDTH:i + 2 * _WIDTH]
                for i in range(0, len(data), 2 * _WIDTH)}
    except (OSError, UnicodeError):
        return {}


def write_index(snapshot: Path, data: bytearray) -> str:
    atomic_create_bytes(snapshot / _INDEX, bytes(data))
    return _INDEX_HEADER + hashlib.sha256(data).hexdigest()
