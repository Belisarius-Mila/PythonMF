from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from app.communication.human_adam_file_access import FileAccessDenied, load_file_access


class LocalFileAccessTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.home = self.root / "home"
        self.home.mkdir()
        self.project = self.root / "repo/Samantha_Agent"
        self.config = self.root / "access.json"
        self.data = {"schema_version": 1, "read_roots": ["~/Downloads", "~/Documents"],
                     "write_roots": ["~/Downloads"]}

    def policy(self, **kwargs):
        self.config.write_text(json.dumps(self.data))
        return load_file_access(home=self.home, project_root=self.project, config_path=self.config, **kwargs)

    def test_document_read_and_download_output_without_creating_directories(self):
        access = self.policy()
        self.assertEqual(access.require(self.home / "Documents/source.txt"), self.home / "Documents/source.txt")
        target = access.require(self.home / "Downloads/result.txt", operation="write")
        target.parent.mkdir()
        target.write_text("output")
        self.assertEqual(target.read_text(), "output")
        self.assertFalse((self.home / "Documents").exists())
        with self.assertRaises(FileAccessDenied):
            access.require(self.home / "Documents/output.txt", operation="write")

    def test_symlink_and_prefix_escape_do_not_gain_write_permission(self):
        access = self.policy()
        downloads = self.home / "Downloads"
        downloads.mkdir()
        outside = self.root / "outside"
        outside.mkdir()
        (downloads / "alias").symlink_to(outside, target_is_directory=True)
        for path in (downloads / "alias/result.txt", self.home / "Downloads-other/result.txt",
                     downloads / "../Documents/result.txt"):
            with self.subTest(path=path), self.assertRaises(FileAccessDenied):
                access.require(path, operation="write")

    def test_sensitive_metadata_and_root_itself_are_not_document_outputs(self):
        access = self.policy()
        for suffix in ("", ".git/config", ".env", ".ssh/id", ".codex/config.toml"):
            with self.subTest(suffix=suffix), self.assertRaises(FileAccessDenied):
                access.require(self.home / "Downloads" / suffix, operation="write")

    def test_invalid_or_protected_configuration_fails_closed(self):
        for value in (str(self.home), "/", str(self.project.parent), str(self.home / ".ssh"), "relative"):
            self.data["read_roots"] = [value]
            self.data["write_roots"] = []
            with self.subTest(value=value), self.assertRaises(FileAccessDenied):
                self.policy()
        self.config.write_text("not json")
        with self.assertRaises(FileAccessDenied):
            load_file_access(project_root=self.project, home=self.home, config_path=self.config)

    def test_root_symlink_cannot_grant_access_to_project_or_secrets(self):
        self.project.mkdir(parents=True)
        (self.home / "Downloads").symlink_to(self.project.parent, target_is_directory=True)
        with self.assertRaises(FileAccessDenied):
            self.policy()

    def test_hard_link_does_not_allow_editing_an_external_file(self):
        import os
        access = self.policy()
        downloads = self.home / "Downloads"
        downloads.mkdir()
        source = self.root / "private.txt"
        source.write_text("preserve")
        os.link(source, downloads / "alias.txt")
        with self.assertRaises(FileAccessDenied):
            access.require(downloads / "alias.txt", operation="write")
        self.assertEqual(source.read_text(), "preserve")

    def test_read_only_role_and_custom_sandbox_do_not_gain_writes(self):
        access = self.policy(writable=False)
        self.assertFalse(access.write_roots)
        access = self.policy()
        self.assertFalse(access.bound_to({"type": "workspaceWrite", "writableRoots": []}).write_roots)
        self.assertFalse(access.bound_to({"type": "readOnly", "writableRoots": list(map(str, access.write_roots))}).write_roots)
        self.assertEqual(access.bound_to({"type": "workspaceWrite", "writableRoots": list(map(str, access.write_roots))}), access)


if __name__ == "__main__":
    unittest.main()
