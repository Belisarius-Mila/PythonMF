"""Freeze committed Italian client/server and sealed private media, without activation."""
from __future__ import annotations

import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

SERVER = "VocabularyIT/vocabulary_it_eclair.py"
ENGINE = "Samantha_Agent/app/vocabulary_fr_multiplayer.py"
PUBLIC = ("docs/vocabulary-it", "docs/data/vocabulary-it-v2.json", "docs/data/vocabulary-it-audio.json",
          "docs/data/vocabulary-it-quiz.json", "docs/data/vocabulary-it-sentence-audio.json",
          "docs/data/vocabulary-it-sentence-pictures.json", "docs/assets/vocabulary-it-v2",
          "docs/assets/vocabulary-it-audio", "docs/assets/vocabulary-it-sentences")
PRIVATE = "private/vocabulary-it-eclair"
ORIGIN = re.compile(r"https://(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+ts\.net:8444\Z")


def cockpit_italian_url(original: str, repo: Path) -> str:
    """Expose only a verified running private service, preserving public learner storage."""
    try:
        from app.vocabulary_it_tailnet import PrivateGame
        status = PrivateGame(repo).status()
        origin = status.get("origin")
        if status.get("running") is not True or not isinstance(origin, str) or not ORIGIN.fullmatch(origin):
            return original
        url = urlsplit(original)
        params = dict(parse_qsl(url.fragment)); params["onlineOrigin"] = origin
        return urlunsplit((url.scheme, url.netloc, url.path, url.query, urlencode(params)))
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, subprocess.SubprocessError):
        return original


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def prepare_release(*, repo: Path, output: Path, expected_head: str, eclair_bundle: Path | None = None) -> dict:
    repo, output = Path(repo).resolve(), Path(output)
    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args])
    if not re.fullmatch(r"[a-f0-9]{40}", expected_head) or git("rev-parse", "HEAD").decode().strip() != expected_head:
        raise ValueError("Exact approved source commit required")
    if output.is_symlink():
        raise ValueError("Preserve symlink output")
    output = output.resolve()
    if output.is_relative_to(repo / ".git") or output.is_relative_to(repo / "docs"):
        raise ValueError("Release must remain private")
    def allowed(name):
        path = Path(name)
        return (not path.is_absolute() and ".." not in path.parts and
                (name in (SERVER, ENGINE) or name.startswith(PRIVATE + "/")
                 or any(name == p or name.startswith(p + "/") for p in PUBLIC)))
    manifest_path = output / "manifest.json"
    if output.exists():
        prior = json.loads(manifest_path.read_text())
        if (prior.get("kind") != "vocabulary-it-private-release-v1" or prior.get("head") != expected_head
                or not {SERVER, ENGINE, "docs/vocabulary-it/eclair.html", PRIVATE + "/rounds.json"}.issubset(prior.get("files", {}))):
            raise ValueError("Existing release belongs to other inputs")
        for name, digest in prior["files"].items():
            if not allowed(name) or (output / name).is_symlink() or _sha(output / name) != digest:
                raise ValueError("Frozen release changed")
        actual = set()
        for path in output.rglob("*"):
            if path.is_symlink():
                raise ValueError("Frozen release contains a symlink")
            if path.is_file():
                actual.add(path.relative_to(output).as_posix())
        if actual != set(prior["files"]) | {"manifest.json"}:
            raise ValueError("Unexpected frozen file")
        return prior
    sys.path.insert(0, str(repo / "VocabularyIT"))
    from vocabulary_it_eclair import load_bundle
    bundle = Path(eclair_bundle) if eclair_bundle is not None else repo / "Samantha_Agent/data/private/vocabulary-it-eclair/prepared-v2"
    if bundle.is_symlink() or bundle.resolve().is_relative_to(repo / "docs"):
        raise ValueError("Sealed Italian content must remain private")
    catalog = load_bundle(bundle)
    archive = git("archive", expected_head, "--", SERVER, ENGINE, *PUBLIC)
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    files = {}
    def write(name, body):
        target = output / name
        target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with target.open("xb") as stream:
            os.chmod(target, 0o600); stream.write(body)
        files[name] = _sha(target)
    with tarfile.open(fileobj=io.BytesIO(archive)) as source:
        for member in source:
            if member.isdir():
                continue
            if not member.isfile() or not allowed(member.name) or member.name.startswith(PRIVATE + "/"):
                raise ValueError("Unsafe public export member")
            write(member.name, source.extractfile(member).read())
    for directory, prefix in ((bundle, PRIVATE), (bundle / "prompt-audio", PRIVATE + "/prompt-audio")):
        manifest = json.loads((directory / "manifest.json").read_text())
        for name in ("manifest.json", *manifest["files"]):
            path = directory / name
            if not allowed(prefix + "/" + name) or path.is_symlink() or not path.resolve().is_relative_to(directory.resolve()):
                raise ValueError("Unsafe private input")
            write(prefix + "/" + name, path.read_bytes())
    frozen = load_bundle(output / PRIVATE)
    if frozen.revision != catalog.revision or frozen.prompt_audio_revision != catalog.prompt_audio_revision:
        raise ValueError("Private source changed during export")
    if git("rev-parse", "HEAD").decode().strip() != expected_head:
        raise ValueError("Source head changed during export")
    result = {"kind": "vocabulary-it-private-release-v1", "head": expected_head, "files": files}
    with manifest_path.open("x") as stream:
        os.chmod(manifest_path, 0o600);json.dump(result, stream, indent=2);stream.write("\n")
    return result
