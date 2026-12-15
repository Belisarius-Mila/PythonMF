import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from app.backup import retention as r
from app.capabilities.registry import get_capability


class BackupRetentionTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.base = Path(scratch.name).resolve()
        self.root = self.base / "backups"
        self.projects = self.root / r.PROJECTS
        self.supplements = self.root / r.SUPPLEMENTS
        self.names = [f"2026010{i}_010101" for i in range(1, 4)]
        for name in self.names:
            path = self.projects / name
            (path / "PythonMF").mkdir(parents=True)
            (path / "codex_home").mkdir()
            supplement = name + "-aaaaaaaa"
            (path / "backup_manifest.txt").write_text(
                f"Profile: recovery\nCamino supplement: {supplement}\n")
            directory = self.supplements / supplement
            directory.mkdir(parents=True)
            (directory / "backup_manifest.json").write_text('{"files":{"file":1}}')
        self.old = self.projects / self.names[0]
        self.latest = self.projects / self.names[-1]
        for key, value in (("BACKUP_ROOT", self.root), ("DISK", self.base),
                           ("RECEIPTS", self.base / "receipts"),
                           ("_volumes", lambda: ["test-volume", "test-disk"])):
            self.enterContext(patch.object(r, key, value))
        self.fingerprint = r.preview()["fingerprint"]

    def apply_plan(self):
        return r.prune(confirmation=r.CONFIRMATION, fingerprint=self.fingerprint)

    def test_exact_confirmation_and_registered_terminal_only(self):
        self.assertEqual(get_capability("prune_backup_snapshots").confirmation_policy.value,
                         "exact_phrase")
        for text in ("", "ano", r.CONFIRMATION[:-1]):
            with self.assertRaises(ValueError):
                r.prune(confirmation=text, fingerprint=self.fingerprint)
        self.assertTrue(self.old.is_dir())

    def test_two_generations_preserve_links_external_files_and_no_replay(self):
        kept = self.latest / "PythonMF/kept"
        kept.write_bytes(b"keep")
        os.link(kept, self.old / "PythonMF/shared")
        (self.old / "PythonMF/link").symlink_to(self.latest)
        (self.root / "other").mkdir()
        state = self.apply_plan()
        self.assertEqual(state["state"], "completed")
        self.assertEqual(len(state["done"]), 2)
        self.assertEqual(kept.read_bytes(), b"keep")
        self.assertTrue((self.root / "other").is_dir())
        self.assertEqual(sorted(p.name for p in self.projects.iterdir()), self.names[1:])
        self.assertEqual(len(list(self.supplements.iterdir())), 2)
        self.old.mkdir()
        self.assertEqual(self.apply_plan(), state)
        self.assertTrue(self.old.is_dir())

    def test_incomplete_requires_explicit_list_and_must_be_old(self):
        incomplete = "20260101_020202"
        (self.projects / incomplete).mkdir()
        self.fingerprint = r.preview()["fingerprint"]
        with self.assertRaises(ValueError):
            self.apply_plan()
        self.assertTrue(self.old.is_dir())
        state = r.prune(confirmation=r.CONFIRMATION, fingerprint=self.fingerprint,
                        incomplete=(incomplete,))
        self.assertEqual(len(state["done"]), 3)
        (self.projects / "20260107_000000").mkdir()
        with self.assertRaises(ValueError):
            r.preview()

    def test_mounted_identity_and_inventory_drift_block_before_unlink(self):
        with patch.object(r, "_volumes", return_value=["changed", "test-disk"]):
            with self.assertRaises(ValueError):
                self.apply_plan()
        (self.latest / "backup_manifest.txt").write_text("Profile: safe")
        with self.assertRaises(ValueError):
            self.apply_plan()
        self.assertTrue(self.old.is_dir())

    def test_missing_protected_supplement_or_swapped_directory_refused(self):
        marker = self.latest / "backup_manifest.txt"
        original = marker.read_text()
        marker.write_text(original.replace(self.names[-1], self.names[0]))
        with self.assertRaises(ValueError):
            r.preview()
        marker.write_text(original)
        self.old.rename(self.base / "moved")
        self.old.symlink_to(self.latest)
        with self.assertRaises(ValueError):
            self.apply_plan()
        self.assertEqual(marker.read_text(), original)

    def test_interruption_stops_further_deletion_and_hides_incomplete_snapshot(self):
        with patch.object(r, "_empty", side_effect=OSError("interruption")):
            with self.assertRaises(OSError):
                self.apply_plan()
        self.assertFalse((self.old / "backup_manifest.txt").exists())
        with self.assertRaises(ValueError):
            self.apply_plan()
        self.assertTrue(self.latest.is_dir())
        self.assertEqual(len(list(self.supplements.iterdir())), 3)
