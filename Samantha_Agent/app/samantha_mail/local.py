"""Owner-only files and an independent macOS Keychain identity."""
import base64
import hashlib
import json
import os
import re
import secrets
import stat
import subprocess
import time

from app.file_persistence import atomic_write_json, exclusive_file_lock
from . import MailError, ROOT


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def private_directory(root):
    root.mkdir(mode=0o700, exist_ok=True)
    info = root.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise MailError("private")


def read_private(path, *, default=None):
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        if default is not None:
            return default
        raise MailError("client") from None
    with os.fdopen(fd, "rb") as handle:
        info = os.fstat(fd)
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                or info.st_mode & 0o077 or info.st_nlink != 1 or info.st_size > 2_000_000):
            raise MailError("private")
        return json.load(handle)


def account(root):
    value = read_private(root / "account.json")["account"]
    if not re.fullmatch(r"[a-zA-Z0-9._+-]+@[a-zA-Z0-9.-]+", value):
        raise MailError("account")
    return value.lower()


def issue(root=ROOT, clock=time.time):
    private_directory(root)
    code = secrets.token_urlsafe(18)
    with exclusive_file_lock(root / "unlock"):
        atomic_write_json(root / "grant.json", {"hash": digest(code), "until": clock() + 120})
    return code


def redeem(root, code, clock=time.time):
    if not isinstance(code, str) or not re.fullmatch("[a-zA-Z0-9_-]{24}", code):
        raise MailError("forbidden")
    private_directory(root)
    with exclusive_file_lock(root / "unlock"):
        grant = read_private(root / "grant.json", default={})
        if clock() >= grant.get("until", 0) or not secrets.compare_digest(grant["hash"], digest(code)):
            raise MailError("forbidden")
        atomic_write_json(root / "grant.json", {})


class Keychain:
    service = "cz.samantha.mail.gmail.readonly"

    def __init__(self, address, run=subprocess.run):
        self.run = run
        self.args = ["-s", self.service, "-a", digest(address)]

    def _call(self, *args, data=None):
        try:
            return self.run(["/usr/bin/security", *args], input=data, text=True,
                            stdout=subprocess.PIPE if not data else subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, timeout=15, check=False)
        except (OSError, subprocess.SubprocessError):
            raise MailError("keychain") from None

    def load(self):
        result = self._call("find-generic-password", *self.args, "-w")
        if result.returncode == 44:
            raise MailError("reauth")
        if result.returncode:
            raise MailError("keychain")
        try:
            value = base64.b64decode(result.stdout.strip(), altchars=b"-_", validate=True).decode()
        except ValueError:
            raise MailError("keychain") from None
        if not value:
            raise MailError("keychain")
        return value

    def store(self, token):
        encoded = base64.urlsafe_b64encode(token.encode()).decode()
        command = " ".join(["add-generic-password", "-U", *self.args, "-w", encoded])
        if self._call("-i", data=command + "\n").returncode or self.load() != token:
            raise MailError("keychain")

    def forget(self):
        if self._call("delete-generic-password", *self.args).returncode not in (0, 44):
            raise MailError("keychain")
