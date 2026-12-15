from __future__ import annotations

import os
import json
import shutil
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

from app.backup.activity_state import record_backup_completed
from app.backup import incremental as backup
from app.backup.directory_index import FileInfo, directory_index
from app.backup.incremental import run_backup
from app.backup.reuse import read_index, saved_key, source_key


class BackupIncrementalTests(unittest.TestCase):
    @contextmanager
    def _shared_activity_state(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            source = base / "PythonMF"
            project = source / "Samantha_Agent"
            state = project / "data/backup/activity_state.json"
            state.parent.mkdir(parents=True)
            state.write_text('{"last_backup_at": "2026-11-08"}\n', encoding="utf-8")
            state.chmod(0o600)
            target = base / "backup"
            old_states = []
            for stamp in ("20261101_000000", "20261108_000000"):
                snapshot = target / "snapshots" / stamp
                old = snapshot / "PythonMF/Samantha_Agent/data/backup/activity_state.json"
                old.parent.mkdir(parents=True)
                if old_states:
                    os.link(old_states[0], old)
                else:
                    shutil.copy2(state, old)
                (snapshot / "backup_manifest.txt").write_text("complete\n", encoding="utf-8")
                old_states.append(old)
            new_state = target / "snapshots/20261115_000000/PythonMF/Samantha_Agent/data/backup/activity_state.json"

            def complete(**kwargs):
                # Exercise the real inode sharing before final state publication.
                self.assertTrue(new_state.samefile(old_states[0]))
                self.assertEqual(new_state.stat().st_nlink, 3)
                record_backup_completed(path=state, **kwargs)

            with (
                patch("app.backup.incremental.SAMANTHA_DIR", project),
                patch("app.backup.incremental._copy_codex_home"),
                patch("app.backup.incremental.RECOVERY_GUIDE", base / "missing"),
                patch("app.backup.incremental.record_backup_completed", side_effect=complete),
            ):
                yield source, target, state, old_states, new_state

    def test_completion_keeps_older_hardlinked_activity_states_unchanged(self):
        with self._shared_activity_state() as (source, target, state, old_states, new_state):
            before = [(p.read_bytes(), p.stat().st_ino, p.stat().st_mtime_ns,
                       p.stat().st_mode) for p in old_states]
            run_backup(mode="execute", profile="safe", backup_root=target,
                       source_root=source, timestamp="20261115_000000", progress_every=0)
            for old, expected in zip(old_states, before):
                self.assertEqual((old.read_bytes(), old.stat().st_ino,
                                  old.stat().st_mtime_ns, old.stat().st_mode), expected)
            self.assertEqual(new_state.read_bytes(), state.read_bytes())
            self.assertEqual(new_state.stat().st_nlink, 1)
            self.assertFalse(new_state.samefile(old_states[0]))
            self.assertEqual(new_state.stat().st_mtime_ns, state.stat().st_mtime_ns)
            self.assertEqual(new_state.stat().st_mode, state.stat().st_mode)
            self.assertEqual(json.loads(new_state.read_text())["last_backup_target"],
                             str(new_state.parents[3]))

    def test_interrupted_activity_replace_preserves_complete_old_bytes(self):
        with self._shared_activity_state() as (source, target, state, old_states, new_state):
            before = [(p.read_bytes(), p.stat().st_mtime_ns) for p in old_states]
            real_replace = os.replace

            def interrupted(src, dst):
                if Path(dst) == new_state:
                    raise OSError("synthetic interrupted activity replacement")
                return real_replace(src, dst)

            with patch("app.file_persistence.os.replace", side_effect=interrupted):
                with self.assertRaisesRegex(OSError, "synthetic interrupted"):
                    run_backup(mode="execute", profile="safe", backup_root=target,
                               source_root=source, timestamp="20261115_000000", progress_every=0)
            for old, expected in zip(old_states, before):
                self.assertEqual((old.read_bytes(), old.stat().st_mtime_ns), expected)
            self.assertEqual(new_state.read_bytes(), before[0][0])
            self.assertEqual(json.loads(new_state.read_text()), {"last_backup_at": "2026-11-08"})
            self.assertEqual(list(new_state.parent.glob(f".{new_state.name}.*.tmp")), [])

    def test_recovery_does_not_touch_live_archive_unless_requested(self):
        from app.backup.restore_tools import list_backup_snapshots_text

        with self._tree() as (source, snapshots, run):
            (source / "file").write_bytes(b"sample")
            with (patch.object(backup, "_is_secure_recovery_target", return_value=True),
                  patch("app.backup.camino.encrypted_target") as check,
                  patch("app.backup.camino.backup_camino", side_effect=AssertionError) as supplement):
                preview = run("01", mode="dry-run", profile="recovery")
                self.assertIn("Camino backup: not_requested", preview)
                self.assertFalse(snapshots.exists())
                result = run("01", profile="recovery")
                self.assertIn("Camino backup: not_requested", result)
                supplement.assert_not_called()
                self.assertGreaterEqual(check.call_count, 2)
            self.assertIn("Camino supplement: not_requested", (snapshots / "01/backup_manifest.txt").read_text())
            self.assertIn("bez ziveho archivu Camina", list_backup_snapshots_text(str(snapshots.parent)))

    def test_live_archive_requires_explicit_boolean_and_recovery(self):
        with (patch.object(backup, "run_backup") as runner, patch("sys.stderr"),
              self.assertRaises(SystemExit)):
            backup.main(["--execute", "--profile", "recovery", "--include"])
        runner.assert_not_called()
        with self._tree() as (source, snapshots, _):
            for profile, value in (("safe", True), ("recovery", "false"), ("recovery", 1)):
                with self.assertRaises(ValueError):
                    run_backup(mode="dry-run", profile=profile, backup_root=snapshots.parent,
                               source_root=source, include_camino=value)
            self.assertFalse(snapshots.exists())

    def test_explicit_recovery_includes_camino_and_does_not_complete_if_it_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            source = base / "source"
            source.mkdir()
            (source / "example.txt").write_text("synthetic")
            target = base / "target"
            with (patch("app.backup.incremental._is_secure_recovery_target", return_value=True),
                  patch("app.backup.incremental._copy_codex_home"),
                  patch("app.backup.incremental.RECOVERY_GUIDE", base / "missing"),
                  patch("app.backup.incremental.record_backup_completed") as completed,
                  patch("app.backup.camino.encrypted_target"),
                  patch("app.backup.camino.backup_camino") as camino):
                camino.return_value = {"state": "completed", "snapshot_id": "verified-camino"}
                run_backup(mode="execute", profile="recovery", backup_root=target,
                           source_root=source, timestamp="one", progress_every=0, include_camino=True)
                manifest = target / "snapshots/one/backup_manifest.txt"
                self.assertIn("Camino supplement: verified-camino", manifest.read_text())
                camino.assert_called_once_with(backup_root=target, mode="execute", use_clones=True)
                completed.reset_mock()
                camino.side_effect = RuntimeError("copy failed")
                with self.assertRaises(RuntimeError):
                    run_backup(mode="execute", profile="recovery", backup_root=target,
                               source_root=source, timestamp="two", progress_every=0, include_camino=True)
                self.assertFalse((target / "snapshots/two/backup_manifest.txt").exists())
                completed.assert_not_called()
                self.assertTrue(manifest.is_file())

    def test_execute_skips_venv_globs_and_uses_completed_snapshot(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "PythonMF"
            backup_root = root / "backup"
            home = root / "home"
            source.mkdir()
            (source / "Samantha_Agent").mkdir()
            (source / "Samantha_Agent" / ".venv_f5tts2").mkdir()
            (source / "Samantha_Agent" / ".venv_f5tts2" / "ignored.py").write_text("skip\n", encoding="utf-8")
            keep = source / "Samantha_Agent" / "keep.txt"
            keep.write_text("keep\n", encoding="utf-8")

            incomplete = backup_root / "snapshots" / "20260603_120000"
            incomplete.mkdir(parents=True)
            previous = backup_root / "snapshots" / "20260602_120000"
            previous_file = previous / "PythonMF" / "Samantha_Agent" / "keep.txt"
            previous_file.parent.mkdir(parents=True)
            previous_file.write_text("keep\n", encoding="utf-8")
            os.utime(previous_file, (keep.stat().st_atime, keep.stat().st_mtime))
            (previous / "backup_manifest.txt").write_text("complete\n", encoding="utf-8")

            with (
                patch("app.backup.incremental.Path.home", return_value=home),
                patch("app.backup.incremental.record_backup_completed"),
            ):
                output = run_backup(
                    mode="execute",
                    profile="safe",
                    backup_root=backup_root,
                    source_root=source,
                    timestamp="20260603_130000",
                    progress_every=0,
                )

            snapshot = backup_root / "snapshots" / "20260603_130000"
            copied = snapshot / "PythonMF" / "Samantha_Agent" / "keep.txt"
            ignored = snapshot / "PythonMF" / "Samantha_Agent" / ".venv_f5tts2" / "ignored.py"

            self.assertIn("Previous snapshot: " + str(previous), output)
            self.assertTrue((snapshot / "backup_manifest.txt").exists())
            self.assertTrue(copied.exists())
            self.assertFalse(ignored.exists())
            self.assertEqual(copied.stat().st_ino, previous_file.stat().st_ino)

    @contextmanager
    def _tree(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            base = Path(temp_dir).resolve()
            source = base / "source"
            source.mkdir()
            target = base / "backup"

            def run(stamp, mode="execute", profile="safe"):
                return run_backup(mode=mode, profile=profile, backup_root=target, source_root=source,
                                  timestamp=stamp, progress_every=0)

            with (patch.object(backup, "SAMANTHA_DIR", source / "Samantha_Agent"),
                  patch.object(backup.Path, "home", return_value=base / "home"),
                  patch.object(backup, "record_backup_completed")):
                yield source, target / "snapshots", run

    @staticmethod
    def _batch(path):
        entries = {}
        for item in path.iterdir():
            info = item.lstat()
            entries[item.name] = FileInfo(*(getattr(info, field) for field in FileInfo._fields))
        return entries

    @unittest.skipUnless(sys.platform == "darwin", "Darwin directory attributes")
    def test_native_directory_index_matches_stat_across_buffers(self):
        with self._tree() as (source, _, _):
            for i in range(720):
                (source / f"číslo {i}").write_bytes(str(i).encode())
            (source / "číslo 0").chmod(0o600)
            (source / "sub").mkdir()
            (source / "link").symlink_to("číslo 1")
            alias = source.parent / "alias"
            alias.symlink_to(source)
            self.assertEqual(directory_index(alias), {})
            entries = directory_index(source)
            self.assertEqual(set(entries), {f"číslo {i}" for i in range(720)})
            for name, info in entries.items():
                path = source / name
                self.assertEqual(saved_key(info), saved_key(path.lstat()))
                self.assertEqual(source_key(path, info), source_key(path, path.lstat()))

    def test_bad_directory_record_falls_back_to_individual_checks(self):
        from app.backup import directory_index as native

        with self._tree() as (source, _, run):
            for i in range(20):
                (source / str(i)).write_bytes(b"v1")
            run("01")
            # One zero-filled record has an impossible record length.
            with patch.object(native, "_BULK", side_effect=[1]) as call:
                result = run("02")
            call.assert_called_once()
            self.assertIn("individual previous file lookups: 20", result)
            self.assertIn("index hits: 20", result)

    def test_batch_clone_and_partial_second_scan(self):
        with self._tree() as (source, snapshots, run):
            for i in range(20):
                (source / str(i)).write_bytes(b"v1")
            run("01")
            prior = self._batch(snapshots / "01/PythonMF")
            with (patch.object(backup, "directory_index", side_effect=[self._batch(source), prior, {}]),
                  patch.object(backup, "clone_file", side_effect=shutil.copy2)):
                preview = run("02", "dry-run")
                self.assertIn("index hits: 20", preview)
                self.assertIn("preview source files read in batches: 20", preview)
                result = run("02")
            self.assertIn("previous files read in batches: 20", result)
            self.assertIn("clones rechecked after batch: 20", result)
            self.assertIn("individual previous file lookups: 20", result)
            self.assertEqual(len(read_index(snapshots / "02")), 20)

    def test_changed_during_batch_prevents_completion_and_unsafe_link(self):
        for clone in (True, False):
            with self.subTest(clone=clone), self._tree() as (source, snapshots, run):
                for i in range(20):
                    (source / str(i)).write_bytes(b"v1")
                run("01")

                def change_prior(previous, destination):
                    previous.write_bytes(b"v2")
                    if clone:
                        shutil.copy2(previous, destination)
                    return clone

                with (patch.object(backup, "directory_index", side_effect=self._batch),
                      patch.object(backup, "clone_file", side_effect=change_prior),
                      self.assertRaisesRegex(OSError, "Previous file changed")):
                    run("02")
                self.assertFalse((snapshots / "02/backup_manifest.txt").exists())
                self.assertFalse((snapshots / "02/file-identities-v1.bin").exists())
                self.assertEqual(backup._latest_completed_snapshot(snapshots.parent), snapshots / "01")

    def test_batch_does_not_authorize_reuse_of_missing_or_altered_entries(self):
        with self._tree() as (source, snapshots, run):
            for i in range(20):
                (source / str(i)).write_bytes(b"v1")
            run("01")
            old = snapshots / "01/PythonMF"
            (old / "0").rename(old / "moved")
            before = (old / "1").stat()
            (old / "1").write_bytes(b"v2")
            os.utime(old / "1", ns=(before.st_atime_ns, before.st_mtime_ns))
            with (patch.object(backup, "directory_index", side_effect=self._batch),
                  patch.object(backup, "clone_file", side_effect=shutil.copy2)):
                result = run("02")
            self.assertIn("clones rechecked after batch: 18", result)
            self.assertIn("individual previous file lookups: 2", result)
            self.assertIn("SHA-256 comparisons: 1", result)
            self.assertIn("files copied: 2", result)
            self.assertEqual((old / "1").read_bytes(), b"v2")
            for i in range(20):
                self.assertEqual((snapshots / "02/PythonMF" / str(i)).read_bytes(), b"v1")

    def test_legacy_to_index_recovery_and_restore_both_generations(self):
        from app.backup.restore_tools import restore_path_from_backup_text

        with self._tree() as (source, snapshots, run):
            old = snapshots / "01/PythonMF"
            old.mkdir(parents=True)
            for i in range(20):
                item = source / f"{i}.txt"
                item.write_bytes(b"v1")
                shutil.copy2(item, old / item.name)
            (old.parent / "backup_manifest.txt").write_text("complete\n")
            codex = Path.home() / ".codex"
            (codex / "sessions").mkdir(parents=True)
            for name in ("config.toml", "history.jsonl", "auth.json", "sessions/test.jsonl"):
                (codex / name).write_bytes(b"test")
            autosave = source / "Samantha_Agent/data/session_autosave"
            autosave.mkdir(parents=True)
            (autosave / "test.jsonl").write_bytes(b"excluded")
            with (patch.object(backup, "_is_secure_recovery_target", return_value=True),
                  patch("app.backup.camino.encrypted_target"),
                  patch("app.backup.camino.backup_camino", side_effect=AssertionError),
                  patch.object(backup, "directory_index", side_effect=self._batch)):
                preview = run("02", "dry-run", "recovery")
                self.assertIn("previous files read in batches: 20", preview)
                self.assertIn("SHA-256 comparisons: 20", run("02", profile="recovery"))
                (source / "0.txt").write_bytes(b"v2")
                self.assertIn("index hits: 22", run("03", profile="recovery"))
            for stamp in ("02", "03"):
                saved = snapshots / stamp
                self.assertEqual(len(read_index(saved)), 23)
                self.assertFalse((saved / "codex_home/auth.json").exists())
                self.assertFalse((saved / "PythonMF/Samantha_Agent/data/session_autosave").exists())
                self.assertEqual((saved / "codex_home/sessions/test.jsonl").read_bytes(), b"test")
            for stamp in ("01", "02", "03"):
                restored = source.parent / f"restore-{stamp}"
                result = restore_path_from_backup_text(
                    "0.txt", snapshot=stamp, user_confirmed=True, local_root=restored,
                    confirmation_text=f"Potvrzuji obnovu 0.txt ze snapshotu {stamp}",
                    backup_root=str(snapshots.parent))
                self.assertIn("Obnova ze zalohy dokoncena", result)
                self.assertEqual((restored / "0.txt").read_bytes(), b"v2" if stamp == "03" else b"v1")

    def test_index_hit_and_same_size_change_with_restored_mtime(self):
        with self._tree() as (source, snapshots, run):
            path = source / "contents"
            path.write_bytes(b"old")
            before = path.stat()
            run("01")
            with patch.object(backup, "_same_contents", side_effect=AssertionError):
                self.assertIn("index hits: 1", run("02"))
            other = source / "replacement"
            other.write_bytes(b"new")
            os.utime(other, ns=(before.st_atime_ns, before.st_mtime_ns))
            other.replace(path)
            self.assertIn("files copied: 1", run("03"))
            for name in ("01", "02", "03"):
                self.assertEqual((snapshots / name / "PythonMF/contents").read_bytes(),
                                 b"new" if name == "03" else b"old")

    def test_same_inode_rewrite_with_restored_mtime_invalidates_index(self):
        with self._tree() as (source, snapshots, run):
            path = source / "file"
            path.write_bytes(b"abc")
            before = path.stat()
            run("01")
            path.write_bytes(b"xyz")
            os.utime(path, ns=(before.st_atime_ns, before.st_mtime_ns))
            self.assertEqual(before.st_ino, path.stat().st_ino)
            self.assertIn("index hits: 0", run("02"))
            self.assertEqual((snapshots / "02/PythonMF/file").read_bytes(), b"xyz")
            self.assertEqual((snapshots / "01/PythonMF/file").read_bytes(), b"abc")

    def test_previous_symlink_must_not_replace_regular_source(self):
        with self._tree() as (source, snapshots, run):
            item = source / "file"
            item.write_bytes(b"abc")
            old = snapshots / "01/PythonMF"
            old.mkdir(parents=True)
            (old / "file").symlink_to(item)
            (old.parent / "backup_manifest.txt").write_text("complete")
            self.assertIn("files copied: 1", run("02"))
            self.assertFalse((snapshots / "02/PythonMF/file").is_symlink())

    def test_indexed_preview_skips_old_tree_but_execute_rechecks_destination(self):
        with self._tree() as (source, snapshots, run):
            (source / "file").write_bytes(b"abc")
            run("01")
            prior_tree = snapshots / "01/PythonMF"
            prior_tree.rename(snapshots / "01/unavailable")
            preview = run("02", "dry-run")
            self.assertIn("Preview uses source identities only", preview)
            self.assertIn("index hits: 1", preview)
            self.assertIn("files copied: 0", preview)
            result = run("02")
            self.assertIn("files copied: 1", result)
            self.assertEqual((snapshots / "02/PythonMF/file").read_bytes(), b"abc")

    def test_bad_index_and_legacy_snapshot_compare_bytes_on_equal_metadata(self):
        with self._tree() as (source, snapshots, run):
            path = source / "file"
            path.write_bytes(b"abc")
            run("01")
            (snapshots / "01/file-identities-v1.bin").write_bytes(b"!" * 64)
            before = path.stat()
            path.write_bytes(b"xyz")
            os.utime(path, ns=(before.st_atime_ns, before.st_mtime_ns))
            self.assertIn("SHA-256 comparisons: 1", run("02"))
            self.assertEqual((snapshots / "02/PythonMF/file").read_bytes(), b"xyz")
            self.assertEqual((snapshots / "01/PythonMF/file").read_bytes(), b"abc")

    def test_changed_previous_file_is_not_reused(self):
        with self._tree() as (source, snapshots, run):
            (source / "file").write_bytes(b"abc")
            run("01")
            prior = snapshots / "01/PythonMF/file"
            before = prior.stat()
            prior.write_bytes(b"xyz")
            os.utime(prior, ns=(before.st_atime_ns, before.st_mtime_ns))
            self.assertIn("files copied: 1", run("02"))
            self.assertEqual((snapshots / "02/PythonMF/file").read_bytes(), b"abc")

    def test_unsupported_clone_uses_link_and_preview_counts_only_candidates(self):
        with self._tree() as (source, snapshots, run):
            (source / "file").write_bytes(b"unchanged")
            run("01")
            preview = run("02", "dry-run")
            self.assertIn("preview reuse candidates (metadata only): 1", preview)
            self.assertIn("files copied: 0", preview)
            self.assertIn("files hard-linked: 0", preview)
            self.assertIn("seconds total:", preview)
            self.assertFalse((snapshots / "02").exists())
            with patch.object(backup, "clone_file", return_value=False):
                result = run("02")
            self.assertIn("files hard-linked: 1", result)
            self.assertTrue((snapshots / "02/PythonMF/file").samefile(snapshots / "01/PythonMF/file"))

    def test_filters_preserve_exclusions_and_symlinks(self):
        with self._tree() as (source, snapshots, run):
            for name in (".env", ".env.private", ".venv_test/a", "Samantha_Agent/data/email/a",
                         "Samantha_Agent/data/session_autosave/x", "nested/a.pyc", "nested/.DS_Store",
                         "Tax/old", "nested/build/x", "nested/keep"):
                path = source / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"sample")
            (source / "link").symlink_to("nested/keep")
            result = run("01")
            self.assertIn("files seen: 2", result)
            self.assertIn("symlinks copied: 1", result)
            self.assertEqual(os.readlink(snapshots / "01/PythonMF/link"), "nested/keep")
            self.assertEqual((snapshots / "01/PythonMF/nested/keep").read_bytes(), b"sample")

    def test_unsafe_recovery_mount_rejected_before_first_write(self):
        with self._tree() as (_, snapshots, run):
            with (patch.object(backup, "_is_secure_recovery_target", return_value=True),
                  patch("app.backup.camino.encrypted_target", side_effect=ValueError("not mounted")),
                  self.assertRaisesRegex(ValueError, "not mounted")):
                run("01", profile="recovery")
            self.assertFalse(snapshots.exists())

    def test_no_manifest_for_failed_copy_or_unsafe_name(self):
        with self._tree() as (source, snapshots, run):
            (source / "sample").write_bytes(b"abc")
            with self.assertRaises(ValueError):
                run("../unsafe")
            with patch.object(backup, "_copy_file_chunked", side_effect=OSError), self.assertRaises(OSError):
                run("01")
            self.assertFalse((snapshots / "01/backup_manifest.txt").exists())
            self.assertIsNone(backup._latest_completed_snapshot(snapshots.parent))

    def test_dry_run_does_not_create_snapshot(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "PythonMF"
            backup_root = root / "backup"
            home = root / "home"
            source.mkdir()
            (source / "file.txt").write_text("x\n", encoding="utf-8")

            with patch("app.backup.incremental.Path.home", return_value=home):
                output = run_backup(
                    mode="dry-run",
                    profile="safe",
                    backup_root=backup_root,
                    source_root=source,
                    timestamp="20260603_130000",
                    progress_every=0,
                )

            self.assertIn("Dry-run hotov", output)
            self.assertFalse((backup_root / "snapshots").exists())


if __name__ == "__main__":
    unittest.main()
