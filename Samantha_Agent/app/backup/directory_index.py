"""Read regular-file identities one directory at a time on 64-bit Darwin.

The result is an optimization only. Missing entries or an unsupported ABI
always require an individual lstat before deciding anything about a file.
"""
from __future__ import annotations

import ctypes
import os
from pathlib import Path
import stat
import struct
import sys
from typing import NamedTuple


class FileInfo(NamedTuple):
    st_dev: int
    st_ino: int
    st_size: int
    st_mode: int
    st_mtime_ns: int
    st_ctime_ns: int


def _darwin_bulk():
    if sys.platform == "darwin" and ctypes.sizeof(ctypes.c_void_p) == 8:
        call = getattr(ctypes.CDLL(None, use_errno=True), "getattrlistbulk", None)
        if call is not None:
            call.argtypes = (ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p,
                             ctypes.c_size_t, ctypes.c_uint64)
            call.restype = ctypes.c_int
            return call
    return None


_BULK = _darwin_bulk()
# Darwin sys/attr.h: RETURNED_ATTRS, NAME, DEVID, OBJTYPE, MODTIME, CHGTIME,
# ACCESSMASK, FILEID and FILE_DATALENGTH. Fields have four-byte alignment.
_COMMON = 0x80000000 | 0x1 | 0x2 | 0x8 | 0x400 | 0x800 | 0x20000 | 0x02000000
_DATA_LENGTH = 0x200
_ATTRS = struct.pack("=HH5I", 5, 0, _COMMON, 0, 0, _DATA_LENGTH, 0)
_HEADER = struct.Struct("=6IiIiI")  # length, returned sets, name reference, device, type
_FIELDS = struct.Struct("=4qIQq")  # timespec x 2, access mask, file ID, data length
_NAME_REF = 24
_NS = 1_000_000_000


def _unpack(buffer, count: int, entries: dict[str, FileInfo]) -> None:
    offset = 0
    for _ in range(count):
        length, common, volume, directory, file, fork, relative, n, dev, kind = (
            _HEADER.unpack_from(buffer, offset)
        )
        end = offset + length
        if (length < _HEADER.size or end > len(buffer) or common != _COMMON
                or volume or directory or fork):
            raise ValueError("Unexpected Darwin directory record")
        if kind == 1:  # VREG. Never infer the contents of a symlink.
            start = offset + _NAME_REF + relative
            if (file != _DATA_LENGTH or start < offset + _HEADER.size + _FIELDS.size
                    or n < 2 or start + n > end):
                raise ValueError("Missing or incomplete file attributes")
            raw = buffer[start:start + n]
            name = os.fsdecode(raw[:-1])
            if (raw[-1] or "\0" in name or "/" in name or name in (".", "..")
                    or name in entries):
                raise ValueError("Ambiguous directory entry")
            mt, mn, ct, cn, mode, ino, size = _FIELDS.unpack_from(buffer, offset + _HEADER.size)
            if not (stat.S_ISREG(mode) and 0 <= mn < _NS and 0 <= cn < _NS and size >= 0):
                raise ValueError("Invalid file attributes")
            entries[name] = FileInfo(dev, ino, size, mode, mt * _NS + mn, ct * _NS + cn)
        offset = end


def directory_index(path: Path) -> dict[str, FileInfo]:
    if _BULK is None:
        return {}
    entries: dict[str, FileInfo] = {}
    try:
        fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            attributes = ctypes.create_string_buffer(_ATTRS)
            buffer = ctypes.create_string_buffer(65536)
            while True:
                count = _BULK(fd, attributes, buffer, len(buffer), 0)
                if count < 0:
                    return {}
                if not count:
                    return entries
                _unpack(buffer, count, entries)
        finally:
            os.close(fd)
    except (OSError, ValueError, struct.error):
        return {}
