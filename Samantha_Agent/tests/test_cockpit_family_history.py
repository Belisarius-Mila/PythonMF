"""Family history is tested with a synthetic local catalog and album only."""

from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from unittest.mock import patch

from app import cockpit, cockpit_family_history
from app.cockpit_frontend import load_frontend_page


class FamilyHistoryTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.catalog = root / "branches.json"
        self.album = root / "RodokmenTest.html"
        self.album.write_bytes(b"<h1>Test</h1>")
        self.rows = [{"title": "Rod A & B", "file": self.album.name},
                     {"title": "Rod C"}, {"title": "Rod D"}, {"title": "Rod E"}]
        self.catalog.write_text(json.dumps(self.rows))
        patcher = patch.multiple(cockpit_family_history, _DOCUMENTS=root, _CATALOG=self.catalog)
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

    def test_interactive_album_is_isolated_and_streamed_unchanged(self):
        status, headers, body = self.get("1")
        self.assertEqual(status, 200)
        self.assertEqual(body, self.album.read_bytes())
        self.assertEqual(int(headers["Content-Length"]), len(body))
        self.assertIn("sandbox allow-scripts", headers["Content-Security-Policy"])
        self.assertNotIn("allow-same-origin", headers["Content-Security-Policy"])
        self.assertIn("no-store", headers["Cache-Control"])
        self.assertEqual(headers["Referrer-Policy"], "no-referrer")
        self.assertEqual(self.get("1", host="untrusted.invalid")[0], 400)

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
