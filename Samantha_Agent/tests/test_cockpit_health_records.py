from base64 import b64encode
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from unittest.mock import patch
from urllib.parse import urlencode

from PIL import Image

from app import cockpit
from app.documents.vault import TextExtractionResult


class HealthRecordsHttpTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.archive_path = Path(temporary.name) / "health" / "records.sqlite3"
        patcher = patch("app.cockpit_health_records.ARCHIVE_PATH", self.archive_path)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), cockpit.CockpitServer().make_handler())
        self.thread = Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.close_server)
        self.host = f"127.0.0.1:{self.server.server_port}"

    def close_server(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def call(self, endpoint, payload=None, headers=None):
        path = endpoint if endpoint.startswith("/") else "/api/health-records/" + endpoint
        connection = HTTPConnection("127.0.0.1", self.server.server_port, timeout=5)
        outgoing = {"Content-Type": "application/json", "Origin": f"http://{self.host}"}
        outgoing.update(headers or {})
        try:
            body = json.dumps(payload) if payload is not None else None
            connection.request("POST" if body else "GET", path, body=body, headers=outgoing)
            response = connection.getresponse()
            return response.status, dict(response.getheaders()), response.read()
        finally:
            connection.close()

    @staticmethod
    def jpeg_document():
        with BytesIO() as data:
            Image.new("RGB", (40, 20), "white").save(data, "JPEG")
            return data.getvalue()

    def test_import_find_download_and_retry_in_selected_profile(self):
        photo = self.jpeg_document()
        document = {"profile": "mila", "content": b64encode(photo).decode(), "filename": "synthetic.jpg",
                    "title": "Ukázková zpráva", "exam_date": "2025-01-03", "transcript": "krční páteř C4/5"}
        with patch("app.health_records.shutil.which", return_value=None):
            status, _, data = self.call("inspect", document)
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(data)["warning"])
        self.assertFalse(self.archive_path.exists())
        status, _, data = self.call("save", document)
        self.assertEqual(status, 200)
        stored = json.loads(data)
        self.assertTrue(stored["created"])
        self.assertEqual(json.loads(self.call("save", {**document, "transcript": "other"})[2]),
                         {"id": stored["id"], "created": False})

        for profile in ("mila", "jana"):
            search = "search?" + urlencode({"profile": profile, "q": "krcni pater C4/5"})
            records = json.loads(self.call(search)[2])["records"]
            self.assertEqual([row["id"] for row in records], [stored["id"]] if profile == "mila" else [])

        original = f"original?profile=mila&id={stored['id']}"
        status, headers, data = self.call(original)
        self.assertEqual(status, 200)
        self.assertEqual(data, photo)
        self.assertIn("synthetic.jpg", headers["Content-Disposition"])
        self.assertEqual(self.call(original.replace("mila", "jana"))[0], 404)
        detail = f"detail?profile=mila&id={stored['id']}"
        self.assertEqual(json.loads(self.call(detail)[2])["transcript"], "krční páteř C4/5")
        self.assertEqual(self.call(detail.replace("mila", "jana"))[0], 404)

        jana = json.loads(self.call("save", {**document, "profile": "jana", "title": "Jiný profil"})[2])
        self.assertTrue(jana["created"])
        self.assertNotEqual(jana["id"], stored["id"])
        records = json.loads(self.call("search?profile=jana")[2])["records"]
        self.assertEqual([row["id"] for row in records], [jana["id"]])

    def test_pdf_preview_and_route_access(self):
        pdf = b"%PDF-1.7\nSynthetic fixture\n%%EOF\n"
        document = {"profile": "mila", "content": b64encode(pdf).decode(), "filename": "mock.pdf"}
        with patch("app.health_records.extract_text", return_value=TextExtractionResult("Ověřený test", "mock", False)):
            status, _, data = self.call("inspect", document)
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(data)["transcript"], "Ověřený test")
        status, _, html = self.call("/health-records/")
        self.assertEqual(status, 200)
        self.assertIn("Nová zpráva".encode(), html)
        for path, body in (("/health-records/", None), ("search?profile=mila", None), ("inspect", document)):
            self.assertEqual(self.call(path, body, {"X-Forwarded-For": "100.64.0.15"})[0], 403)
        self.assertEqual(self.call("inspect", document, {"Origin": "https://unrelated.example"})[0], 403)
        self.assertEqual(self.call("inspect", {**document, "profile": "other"})[0], 400)
        self.assertEqual(self.call("inspect", {**document, "content": b64encode(b"plain html").decode()})[0], 400)
        self.assertEqual(self.call("save", {**document, "title": "Test", "exam_date": "2026-02-31"})[0], 400)
        self.assertFalse(self.archive_path.exists())
