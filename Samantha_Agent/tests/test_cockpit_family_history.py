"""Family history is tested with a synthetic local catalog and album only."""

from contextlib import contextmanager
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from app import cockpit, cockpit_family_history
from app.cockpit_frontend import load_frontend_page


class FamilyHistoryTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.catalog = root / "branches.json"
        self.cockpit = root / "Cockpit"
        self.folder = self.cockpit / "Genealogie"
        self.folder.mkdir(parents=True)
        self.album = self.folder / "RodokmenTest.html"
        self.album.write_bytes(b"<h1>Test</h1>")
        self.rows = [{"title": "Rod A & B", "file": self.album.name},
                     {"title": "Rod C"}, {"title": "Rod D"}, {"title": "Rod E"}]
        self.catalog.write_text(json.dumps(self.rows))
        patcher = patch.multiple(cockpit_family_history, _COCKPIT_ROOT=self.cockpit, _CATALOG=self.catalog)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), cockpit.CockpitServer().make_handler())
        thread = Thread(target=self.server.serve_forever, kwargs={"poll_interval": .03}, daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def get(self, suffix="", host="localhost"):
        conn = HTTPConnection(*self.server.server_address, timeout=5)
        try:
            conn.request("GET", "/family-history/" + suffix, headers={"Host": host})
            response = conn.getresponse()
            return response.status, response.headers, response.read()
        finally:
            conn.close()

    def test_toolbar_and_menu(self):
        self.assertRegex(load_frontend_page("cockpit"), r'Zdraví</a>\s*<a [^>]+href="/family-history/">Rodinná historie')
        status, headers, body = self.get()
        self.assertEqual(status, 200)
        self.assertIn("no-store", headers["Cache-Control"])
        page = body.decode()
        self.assertIn('href="/"', page)
        self.assertIn('href="/family-history/1"', page)
        self.assertIn('Rod A &amp; B', page)
        self.assertNotIn(self.album.name, page)
        self.assertEqual(page.count("disabled>"), 3)
        status, headers, image = self.get("harvest.webp")
        self.assertEqual((status, headers["Content-Type"], image[8:12]), (200, "image/webp", b"WEBP"))

    def test_interactive_album_is_isolated_and_delivered_unchanged(self):
        status, headers, body = self.get("1")
        self.assertEqual(status, 200)
        self.assertEqual(body, self.album.read_bytes())
        self.assertEqual(int(headers["Content-Length"]), len(body))
        self.assertIn("sandbox allow-scripts", headers["Content-Security-Policy"])
        self.assertNotIn("allow-same-origin", headers["Content-Security-Policy"])
        self.assertIn("no-store", headers["Cache-Control"])
        self.assertEqual(headers["Referrer-Policy"], "no-referrer")
        self.assertEqual(self.get("1", host="untrusted.invalid")[0], 400)

    def test_only_local_copy_even_with_an_identical_name_in_documents(self):
        documents = self.catalog.parent / "Documents"
        documents.mkdir()
        (documents / self.album.name).write_bytes(b"cloud")
        with patch.object(Path, "home", return_value=self.catalog.parent):
            self.assertEqual(self.get("1")[2], self.album.read_bytes())
            self.album.rename(self.album.with_suffix(".old"))
            self.assertEqual(self.get("1")[0], 404)
            self.assertIn("Soubor není dostupný", self.get()[2].decode())

    def test_neither_directory_can_be_redirected(self):
        for folder in (self.folder, self.cockpit):
            with self.subTest(folder=folder.name):
                real = folder.rename(folder.with_suffix(".real"))
                folder.symlink_to(real, target_is_directory=True)
                try:
                    self.assertEqual(self.get()[2].count(b"disabled>"), 4)
                    self.assertIn(self.get("1")[0], (404, 503))
                finally:
                    folder.unlink()
                    real.rename(folder)

    def test_cloud_placeholder_is_disabled_without_reading_it(self):
        real_stat = os.stat
        flag = 0x40000000

        def metadata(path, *args, **kwargs):
            info = real_stat(path, *args, **kwargs)
            if path == self.album.name and kwargs.get("dir_fd") is not None:
                return SimpleNamespace(st_mode=info.st_mode, st_flags=flag)
            return info

        with patch.object(cockpit_family_history, "_DATALESS", flag), patch.object(os, "stat", metadata):
            self.assertEqual(self.get()[2].count(b"disabled>"), 4)
            self.assertEqual(self.get("1")[0], 404)

    def test_failed_or_short_read_returns_complete_error_page(self):
        album = cockpit_family_history._album

        @contextmanager
        def faulty(name):
            with album(name) as (stream, info):
                reader = Mock(wraps=stream)
                reader.read.side_effect = failure
                yield reader, info

        for failure in (OSError("unavailable"), [b"short"]):
            with self.subTest(failure=failure), patch.object(cockpit_family_history, "_album", faulty):
                status, headers, body = self.get("1")
                self.assertEqual(status, 503)
                self.assertEqual(len(body), int(headers["Content-Length"]))
                self.assertIn("Zpět na výběr rodů", body.decode())
                self.assertNotIn(str(self.album).encode(), body)

    def test_only_selected_regular_files(self):
        for suffix in ("2", "0", "5", self.album.name, "../branches.json", "%2e%2e%2fbranches.json"):
            self.assertEqual(self.get(suffix)[0], 404)
        linked = self.album.with_name("RodokmenLink.html")
        linked.symlink_to(self.album)
        for name in (linked.name, "../" + self.album.name, str(self.album), "RodokmenMissing.html", "branches.json"):
            self.rows[0]["file"] = name
            self.catalog.write_text(json.dumps(self.rows))
            self.assertEqual(self.get("1")[0], 404)
            self.assertEqual(self.get()[2].count(b"disabled>"), 4)
        self.catalog.write_text("{")
        self.assertEqual(self.get("1")[0], 404)
        self.assertNotIn(str(self.album.parent).encode(), self.get()[2])
