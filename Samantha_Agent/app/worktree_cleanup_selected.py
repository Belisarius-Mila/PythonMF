"""One-shot, explicitly approved retirement of selected legacy worktrees.

This never expands the hourly policy. Published history and a verified compact
archive preserve recovery before ordinary, non-force Git worktree removal.
"""
from __future__ import annotations

import gzip
import hashlib
import json
from pathlib import Path
import re
import shutil

from app.file_persistence import exclusive_file_lock
from app.worktree_cleanup import CONFIRMATION, Housekeeping, digest
from app.worktree_cleanup_v2 import PublishedCleanup


class _SelectedRoots(Housekeeping):
    def __init__(self, service, roots):
        super().__init__(service.project, worktrees=service.base,
                         busy_probe=service.busy_probe, clock=service.clock)
        self.root = service.root / "selected"
        self.roots = roots

    def _path(self, name):
        if name not in self.roots or not re.fullmatch(r"(?:data|will)-[a-z0-9][a-z0-9-]*", name):
            raise ValueError("An explicitly selected disposable workspace is required")
        path = Path(self.roots[name])
        direct = path == self.base / name
        nested = path == self.base / name / self.repo.name
        if (not (direct or nested) or self.base.resolve() != self.base
                or path.resolve() != path or path.is_symlink()):
            raise ValueError("Workspace root escaped its approved layout")
        marker = path / ".git"
        if not path.is_dir() or not marker.is_file() or marker.is_symlink():
            raise ValueError("Not a regular linked worktree")
        common = Path(self._git(path, "rev-parse", "--git-common-dir").stdout.decode().strip())
        if (path / common).resolve() != self.repo / ".git":
            raise ValueError("Foreign repository")
        # Even an idle project binding is protected; a process probe alone is insufficient.
        bindings = self.repo / ".git/human-adam-projects"
        if bindings.exists():
            if bindings.resolve() != bindings:
                raise ValueError("Aliased project ownership registry")
            for record in bindings.glob("*/*/workspace.json"):
                if record.resolve() != record:
                    raise ValueError("Aliased project ownership record")
                value = json.loads(record.read_text())
                if value.get("workspace_root") == str(path):
                    raise ValueError("Managed project workspaces must be retained")
        return path


class SelectedCleanup:
    def __init__(self, service=None):
        self.h = service or Housekeeping()
        self.root = self.h.root / "selected"

    def _id(self, request_id):
        if not isinstance(request_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{12,80}", request_id):
            raise ValueError("Stable request identity required")
        return request_id

    def _write(self, relative, value):
        self.h._write("selected/" + relative, value)

    def _read(self, relative):
        return self.h._read("selected/" + relative, None)

    def _sources(self):
        return {str(p.relative_to(self.h.project)): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in (self.h.project / "app/worktree_cleanup.py",
                          self.h.project / "app/worktree_cleanup_v2.py",
                          self.h.project / "app/worktree_cleanup_selected.py",
                          self.h.project / "scripts/workspace_housekeeping.py")}

    def _heads(self):
        g = lambda *a: self.h._git(self.h.repo, *a).stdout.decode().strip()
        if g("branch", "--show-current") != "main" or g("status", "--porcelain=v1", "--untracked-files=all"):
            raise ValueError("A clean canonical main is required")
        head, origin = g("rev-parse", "main"), g("rev-parse", "origin/main")
        if self.h._git(self.h.repo, "merge-base", "--is-ancestor", origin, head, check=False).returncode:
            raise ValueError("Divergent main must be preserved")
        from app.communication.luna_release import LunaReleaseStore
        job = LunaReleaseStore(self.h.project / "data/private/communication/luna_release").status().get("job") or {}
        if job.get("active"):
            raise ValueError("Wait for the original active release")
        return {"head": head, "origin": origin}

    def _resolve(self, names):
        if not names or len(set(names)) != len(names):
            raise ValueError("Select distinct explicitly completed workspace names")
        linked = self.h._linked()
        roots = {}
        for name in names:
            if not isinstance(name, str) or not re.fullmatch(r"(?:data|will)-[a-z0-9][a-z0-9-]*", name):
                raise ValueError("Only named disposable data/will workspaces are supported")
            paths = [p for p in (self.h.base / name, self.h.base / name / self.h.repo.name)
                     if str(p) in linked]
            if len(paths) != 1:
                raise ValueError("Selected workspace is missing or ambiguous")
            roots[name] = str(paths[0])
        return roots

    def _scan(self, cleaner, name, origin):
        scan = cleaner.scan(name)
        if self.h._git(self.h.repo, "merge-base", "--is-ancestor", scan["head"], origin, check=False).returncode:
            raise ValueError("Workspace history has not been published")
        path = cleaner.h._path(name)
        scan.update(path=str(path), branch=cleaner.h._linked()[str(path)].get("branch"),
                    marker_sha256=hashlib.sha256((path / ".git").read_bytes()).hexdigest())
        scan["fingerprint"] = digest({"inventory": scan["fingerprint"], "path": scan["path"],
                                       "marker": scan["marker_sha256"]})
        return scan

    def _verify_archive(self, scan):
        archive = self.root / "preserved"
        manifest = archive / (scan["fingerprint"] + ".json.gz")
        if manifest.resolve() != manifest or json.loads(gzip.decompress(manifest.read_bytes())) != scan:
            raise ValueError("Full preservation manifest does not match")
        for record in scan["records"]:
            if record["kind"] == "deleted":
                continue
            if record.get("in_git"):
                self.h._git(self.h.repo, "cat-file", "-e", record["git_blob"] + "^{blob}")
            else:
                item = archive / "objects" / record["sha256"]
                if item.resolve() != item or hashlib.sha256(item.read_bytes()).hexdigest() != record["sha256"]:
                    raise ValueError("Preserved unique data cannot be verified")

    def prepare(self, *, completed_names, request_id):
        request_id = self._id(request_id)
        with exclusive_file_lock(self.h.root / "operation"):
            heads = self._heads()
            names = sorted(completed_names)
            roots = self._resolve(names)
            prior = self._read("plans/" + request_id + ".json")
            if prior:
                if prior.get("sha256") != digest(prior.get("plan")) or prior["plan"]["roots"] != roots:
                    raise ValueError("Original request belongs to a different plan")
                return prior
            cleaner = PublishedCleanup(_SelectedRoots(self.h, roots))
            scans = [self._scan(cleaner, name, heads["origin"]) for name in names]
            for scan in scans:
                cleaner._preserve(scan)
                self._verify_archive(scan)
            if self._heads() != heads:
                raise ValueError("Source changed during preservation")
            for scan in scans:
                if self._scan(cleaner, scan["name"], heads["origin"]) != scan:
                    raise ValueError("Workspace changed during preservation")
            plan = {"request_id": request_id, "source": heads, "sources": self._sources(),
                    "roots": roots, "worktrees": scans, "preservation_verified": True,
                    "scope": "selected worktrees only; no branches, services, autosave or cache archives"}
            envelope = {"plan": plan, "sha256": digest(plan)}
            self._write("plans/" + request_id + ".json", envelope)
            return envelope

    def execute(self, *, request_id, proposal_sha256, confirmation):
        request_id = self._id(request_id)
        if confirmation != CONFIRMATION:
            raise ValueError("Exact current global confirmation required")
        with exclusive_file_lock(self.h.root / "operation"):
            envelope = self._read("plans/" + request_id + ".json")
            if not envelope or envelope.get("sha256") != proposal_sha256 or digest(envelope.get("plan")) != proposal_sha256:
                raise ValueError("Approved plan differs")
            plan = envelope["plan"]
            receipt = self._read("operations/" + request_id + ".json")
            if receipt:
                if receipt.get("digest") != proposal_sha256:
                    raise ValueError("Original operation identity differs")
                if receipt.get("state") == "completed":
                    return receipt
                raise ValueError("Uncertain original operation requires inspection; never replay")
            heads = self._heads()
            if heads["head"] != plan["source"]["head"] or self._sources() != plan["sources"]:
                raise ValueError("Source changed after approval")
            if self.h._git(self.h.repo, "merge-base", "--is-ancestor", plan["source"]["origin"], heads["origin"], check=False).returncode:
                raise ValueError("Published history changed")
            if self._resolve(sorted(plan["roots"])) != plan["roots"]:
                raise ValueError("Selected layout changed")
            cleaner = PublishedCleanup(_SelectedRoots(self.h, plan["roots"]))
            for scan in plan["worktrees"]:
                self._verify_archive(scan)
                if self._scan(cleaner, scan["name"], heads["origin"]) != scan:
                    raise ValueError("Selected workspace changed after approval")
            result = {"request_id": request_id, "digest": proposal_sha256, "state": "executing",
                      "free_before_bytes": shutil.disk_usage(self.h.project).free, "removed": []}
            self._write("operations/" + request_id + ".json", result)
            try:
                for scan in plan["worktrees"]:
                    result.update(current=scan["name"], stage="recheck")
                    self._write("operations/" + request_id + ".json", result)
                    if self._heads()["head"] != heads["head"] or self._scan(cleaner, scan["name"], heads["origin"]) != scan:
                        raise ValueError("Source or workspace changed before removal")
                    self._verify_archive(scan)
                    path = cleaner.h._path(scan["name"])
                    result["stage"] = "normalization"
                    self._write("operations/" + request_id + ".json", result)
                    if scan["dirty"]:
                        cleaner._git(path, "restore", "--source=HEAD", "--staged", "--worktree", "--", ".")
                    for relative in scan["untracked"]:
                        item = path / relative
                        if item.is_file() or item.is_symlink():
                            item.unlink()
                    result["stage"] = "removal"
                    self._write("operations/" + request_id + ".json", result)
                    cleaner._git(self.h.repo, "worktree", "remove", str(path))
                    if scan["branch"] and self.h._git(self.h.repo, "rev-parse", scan["branch"]).stdout.decode().strip() != scan["head"]:
                        raise ValueError("Original branch changed")
                    result["removed"].append(scan["name"])
                    self._write("operations/" + request_id + ".json", result)
                result.update(state="completed", stage="verified",
                              free_after_bytes=shutil.disk_usage(self.h.project).free)
                result["free_change_bytes"] = result["free_after_bytes"] - result["free_before_bytes"]
            except Exception as error:
                result.update(state="attention", error_type=type(error).__name__)
                self._write("operations/" + request_id + ".json", result)
                raise
            self._write("operations/" + request_id + ".json", result)
            return result
