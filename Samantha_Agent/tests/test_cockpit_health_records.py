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
from app.health_records import suggest_report_title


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

    def test_report_title_suggestion_uses_exam_heading_and_avoids_patient_details(self):
        cases = {
            "Jan Test\nNález:\nMR:\nMRI C a Th patere\nText pacienta": "MRI krční a hrudní páteře",
            "Vyšetření: CT břicha": "CT břicha",
            "Propouštěcí zpráva\nCT hlavy": "Propouštěcí zpráva",
            "Laboratorní výsledky\nSyntetická tabulka": "Laboratorní výsledky",
            "Jméno a číslo 9999999999": "Lékařská zpráva",
            "": "Zdravotní dokument",
        }
        for transcript, title in cases.items():
            with self.subTest(title=title):
                self.assertEqual(suggest_report_title(transcript), title)
        content = b64encode(b"%PDF-1.7\nSynthetic fixture\n%%EOF\n").decode()
        with patch('app.health_records.extract_text', return_value=TextExtractionResult('MRI C a Th páteře', 'pdf', False)):
            status, _, data = self.call('inspect', {'profile': 'mila', 'content': content})
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(data)['suggested_title'], 'MRI krční a hrudní páteře')

    def test_rename_existing_report_checks_profile_revision_and_updates_fulltext(self):
        original = self.jpeg_document()
        initial = {'profile': 'mila', 'content': b64encode(original).decode(), 'filename': 'IMG_1234.jpg',
                   'title': 'IMG_1234', 'transcript': 'MRI C a Th páteře'}
        status, _, data = self.call('save', initial)
        self.assertEqual(status, 200)
        record_id = str(json.loads(data)['id'])
        detail = f'detail?profile=mila&id={record_id}'
        suggestion = json.loads(self.call(detail)[2])['suggested_title']
        self.assertEqual(suggestion, 'MRI krční a hrudní páteře')
        rename = {'profile': 'mila', 'id': record_id, 'expected_title': 'IMG_1234', 'title': suggestion}
        self.assertEqual(self.call('rename', {**rename, 'profile': 'jana'})[0], 404)
        self.assertEqual(self.call('rename', rename)[0], 200)
        self.assertEqual(self.call('rename', {**rename, 'title': 'Přepsaný název'})[0], 400)
        self.assertEqual(json.loads(self.call(detail)[2])['title'], suggestion)
        self.assertEqual(json.loads(self.call('search?profile=mila&q=IMG_1234')[2])['records'], [])
        self.assertEqual(len(json.loads(self.call('search?profile=mila&q=krcni')[2])['records']), 1)
        self.assertEqual(self.call(f'original?profile=mila&id={record_id}')[2], original)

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
