from base64 import b64encode
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from io import BytesIO
import json
import sqlite3
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from urllib.parse import urlencode

from PIL import Image

from app import cockpit
from app.documents.vault import TextExtractionResult
from app.health_advisor import ASSESSMENT, PRODUCT_CHECK, VERIFICATION, HealthAdvisor, _stock
from app.health_records import suggest_report_title
from app.health_pharmacy import label_expiry
from app.lekarna.models import DomaciLek
from app.lekarna.sukl_advice import verified_product
from app.lekarna.sukl_dlp import exact_product_codes


def assessment(urgency="information", candidates=None, *, medicine_requested=False):
    return {"urgency": urgency, "summary": "Vysvětlení zkušebního nálezu.",
            "possibilities": ["Příčinu nelze určit na dálku."], "next_steps": [],
            "examinations": ["Prober s lékařem, zda má smysl kontrolní vyšetření."],
            "warning_signs": [], "questions": [], "candidates": candidates or [],
            "medicine_requested": medicine_requested, "inventory_refs": []}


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
    def jpeg_document(color="white"):
        with BytesIO() as data:
            Image.new("RGB", (40, 20), color).save(data, "JPEG")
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

    def test_advisor_reads_full_markdown_for_selected_profile_and_refreshes_after_import(self):
        requests = []

        def model(prompt, schema, evidence):
            requests.append(evidence)
            return {**assessment(), "summary": f"Cvičné vysvětlení podle [Z{record_id}]."}

        advisor = HealthAdvisor(model=model, inventory=lambda question, profile: ([], True),
                                launcher=lambda work: work())
        with patch("app.cockpit_health_records.ADVISOR", advisor):
            photo = b64encode(self.jpeg_document()).decode()
            report = {"content": photo, "filename": "synthetic.jpg",
                      "title": "Cvičné MR krční páteře", "transcript": "Uložený cvičný nález páteře. " + "x" * 2500}
            record_id = json.loads(self.call("save", {**report, "profile": "mila"})[2])["id"]
            self.assertEqual(self.call("save", {**report, "profile": "jana",
                                               "transcript": "Jiný cvičný profil."})[0], 200)
            mila_md = self.archive_path.with_name("records-mila.md")
            jana_md = self.archive_path.with_name("records-jana.md")
            self.assertIn(report["transcript"], mila_md.read_text())
            self.assertNotIn("Jiný cvičný profil.", mila_md.read_text())
            self.assertIn("Jiný cvičný profil.", jana_md.read_text())
            options = {"profile": "mila", "question": "Vysvětli krční páteř."}
            page = self.call("/health-records/")[2]
            self.assertIn(b"/health-records/advisor.js", page)
            self.assertNotIn(b'id="advice-reports"', page)
            self.assertEqual(self.call("/health-records/advisor.js")[1]["Content-Type"],
                             "application/javascript; charset=utf-8")
            self.assertEqual(self.call("advice/prepare", options, {"Origin": "https://unrelated.example"})[0], 403)
            self.assertEqual(self.call("advice/prepare", options, {"X-Forwarded-For": "100.64.0.15"})[0], 403)
            preview = json.loads(self.call("advice/prepare", options)[2])
            self.assertNotIn("reports", preview)
            added_report = "Cvičná zpráva přidaná po přípravě dotazu."
            self.assertEqual(self.call("save", {**report, "profile": "mila",
                                               "content": b64encode(self.jpeg_document("gray")).decode(),
                                               "transcript": added_report})[0], 200)
            self.assertIn(added_report, mila_md.read_text())
            self.assertEqual(self.call("rename", {"profile": "mila", "id": str(record_id),
                                                 "title": "Jiný název", "expected_title": report["title"]})[0], 200)
            self.assertIn("Jiný název", mila_md.read_text())
            start = {"profile": "mila", "review_id": preview["review_id"]}
            self.assertEqual(self.call("advice/start", {**start, "report_ids": [record_id], "confirmed": True})[0], 400)
            start["report_scope"] = "profile"
            self.assertEqual(self.call("advice/start", start)[0], 400)
            self.assertEqual(self.call("advice/start", {**start, "profile": "jana", "confirmed": True})[0], 400)
            self.assertEqual(requests, [])
            sent = {**start, "confirmed": True}
            result = json.loads(self.call("advice/start", sent)[2])
            self.assertEqual(result["state"], "done")
            self.assertEqual(result["reports"][0]["reference"], f"Z{record_id}")
            self.assertEqual(json.loads(self.call("advice/start", sent)[2]), result)
            status = "advice/status?" + urlencode({"profile": "mila", "review_id": preview["review_id"]})
            self.assertEqual(json.loads(self.call(status)[2]), result)
            self.assertEqual(self.call(status.replace("mila", "jana"))[0], 400)
            self.assertEqual(len(requests), 1)
            self.assertEqual(requests[0]["reports_markdown"], mila_md.read_text())
            self.assertNotIn("original", requests[0])

            other = json.loads(self.call("advice/prepare", {**options, "profile": "jana", "record_id": record_id})[2])
            other_result = json.loads(self.call("advice/start", {
                **sent, "profile": "jana", "review_id": other["review_id"]})[2])
            self.assertEqual(other_result["reports"], [])
            self.assertEqual(requests[-1]["reports_markdown"], jana_md.read_text())
            self.assertEqual(requests[-1]["focus_reference"], "")

    def test_emergency_uses_local_result_without_opening_archive(self):
        advisor = HealthAdvisor(
            model=lambda *args: self.fail("Volání modelu při naléhavých příznacích"),
            inventory=lambda *args: self.fail("Otevírání lékárny při naléhavých příznacích"),
        )
        with patch("app.cockpit_health_records.ADVISOR", advisor):
            for question in ("Nemůžu se nadechnout.", "Cítím náhlý tlak na hrudi.", "Nedaří se ho probudit."):
                result = json.loads(self.call("advice/prepare", {"profile": "jana", "question": question})[2])
                self.assertEqual(result["urgency"], "emergency")
                self.assertIn("155", result["action"])
                self.assertNotIn("review_id", result)
        self.assertFalse(self.archive_path.exists())


    def test_advice_profile_reuses_calendar_age_and_persists_each_person(self):
        people = [
            SimpleNamespace(person_id="m", display_name="Miloslav", relation="", active=True, birth_date=date(1965, 1, 1)),
            SimpleNamespace(person_id="j1", display_name="Jana", relation="Cvičná první", active=True, birth_date=date(1964, 1, 1)),
            SimpleNamespace(person_id="j2", display_name="Jana", relation="Cvičná druhá", active=True, birth_date=date(1944, 1, 1)),
        ]
        with patch("app.health_records.load_family_people", return_value=people):
            mila = json.loads(self.call("advice/profile?profile=mila")[2])
            self.assertEqual(mila["age_source"], "calendar")
            jana = json.loads(self.call("advice/profile?profile=jana")[2])
            self.assertIsNone(jana["age"])
            self.assertEqual(len(jana["calendar_choices"]), 2)
            self.assertEqual(self.call("advice/profile", {"profile": "jana", "person_id": "m"})[0], 400)
            self.assertEqual(self.call("advice/profile", {"profile": "jana", "person_id": "j1",
                             "medication": "Cvičné údaje", "risks": "Žádné"})[0], 200)
            jana = json.loads(self.call("advice/profile?profile=jana")[2])
            self.assertEqual(jana["age_source"], "calendar")
            self.assertEqual(jana["medication"], "Cvičné údaje")
            self.assertEqual(json.loads(self.call("advice/profile?profile=mila")[2])["medication"], "")
            self.assertEqual(json.loads(self.call("search?profile=jana")[2])["records"], [])


    def test_existing_profile_confirmation_date(self):
        self.archive_path.parent.mkdir()
        with sqlite3.connect(self.archive_path) as db:
            db.execute("CREATE TABLE advice_profiles(profile TEXT PRIMARY KEY, birth_date, person_id, medication, risks)")
            db.execute("INSERT INTO advice_profiles VALUES('mila','1980-02-01','','Cvičná položka','žádné')")
        with patch("app.health_records.load_family_people", return_value=[]):
            before = json.loads(self.call("advice/profile?profile=mila")[2])
            self.assertEqual(before["confirmed_on"], "")
            after = json.loads(self.call("advice/profile", {"profile": "mila", **before})[2])
            self.assertEqual(after["confirmed_on"], date.today().isoformat())
            self.assertEqual(after["medication"], before["medication"])
            self.assertEqual(json.loads(self.call("advice/profile?profile=jana")[2])["confirmed_on"], "")

    def test_local_inventory_filter_and_photos_do_not_call_advisor(self):
        directory = self.archive_path.parent / "Leky_v_Krabickach"
        directory.mkdir(parents=True)
        (directory / "preview.jpg").write_bytes(self.jpeg_document())
        (directory / "link.jpg").symlink_to(directory / "preview.jpg")
        def item(name, source, expiry):
            fields = dict.fromkeys(DomaciLek.__dataclass_fields__, "")
            fields.update(nazev=name, zdroj=source, expirace=expiry, Search_Tags=name)
            return DomaciLek(**fields)

        items = [item("Ukázka", "Leky_v_Krabickach/preview.jpg", ""),
                 item("Druhá", "Leky_v_Krabickach/link.jpg", "12/2000"),
                 item("Třetí", "../preview.jpg", "12/2099")]
        with patch("app.health_pharmacy.DEFAULT_PHOTO_DIR", directory), \
                patch("app.health_pharmacy.load_active_domaci_leky", return_value=items), \
                patch("app.cockpit_health_records.ADVISOR") as advisor:
            payload = {"profile": "mila", "query": "ukazka"}
            self.assertEqual(self.call("advice/inventory", payload, {"X-Forwarded-For": "100.64.0.15"})[0], 403)
            row, = json.loads(self.call("advice/inventory", payload)[2])["items"]
            self.assertTrue(row["photo"])
            self.assertNotIn("zdroj", row)
            photo = "advice/photo?profile=mila&ref=" + row["ref"]
            status, headers, image = self.call(photo)
            self.assertEqual(status, 200)
            self.assertIn("no-store", headers["Cache-Control"])
            self.assertTrue(image.startswith(b"\xff\xd8"))
            self.assertEqual(self.call(photo, headers={"X-Forwarded-For": "100.64.0.15"})[0], 403)
            self.assertEqual(self.call("advice/photo?profile=mila&ref=../preview.jpg")[0], 400)
            items.reverse()
            rows = json.loads(self.call("advice/inventory", {"profile": "mila"})[2])["items"]
            self.assertEqual(rows[-1]["ref"], row["ref"])
            self.assertFalse(any(i["photo"] for i in rows[:2]))
            expired, = json.loads(self.call("advice/inventory", {"profile": "jana", "expiry": "expired"})[2])["items"]
            self.assertFalse(expired["can_confirm_package"])
            self.assertEqual(expired["name"], "Druhá")
            self.assertEqual(self.call("advice/photo?profile=mila&ref=" + expired["ref"])[0], 400)
            with patch("app.health_pharmacy.inspect_file", return_value={"transcript": "ALFA\n90 mg tablety\nEXP 12/2038", "warning": ""}):
                payload = {"profile": "mila", "content": b64encode(image).decode()}
                photo = json.loads(self.call("advice/inspect-package", payload)[2])
                self.assertNotIn("strength", photo)
                self.assertEqual(photo["name"], "ALFA")
                self.assertEqual(photo["expiry"], "12/2038")
            self.assertFalse(advisor.mock_calls)
        self.assertFalse(self.archive_path.exists())


class HealthAdvisorMedicineTests(unittest.TestCase):
    class Archive:
        def advisor_profile(self, profile):
            return {"age": None, "medication": "", "risks": ""}

        def advisor_snapshot(self, profile):
            return "# Cvičné zprávy", []

    def test_follow_up_only_shows_new_advice_and_keeps_urgent_instructions(self):
        for urgency in ("doctor", "today"):
            with self.subTest(urgency=urgency):
                def model(prompt, schema, evidence):
                    self.assertIn("Navazující odpověď", prompt)
                    self.assertIn("Původní cvičný krok.", evidence["user_context"][0])
                    return {**assessment(urgency), "summary": "Nová přímá odpověď.",
                            "next_steps": ["Původní cvičný krok."],
                            "warning_signs": ["Nové cvičné varování."]}

                advisor = HealthAdvisor(model=model, inventory=lambda *args: ([], True),
                                        launcher=lambda work: work())
                preview = advisor.prepare(self.Archive(), "mila", {
                    "question": "A co když se to změnilo?",
                    "history": ["Cvičná otázka.\nPůvodní cvičný krok.\nPříčinu nelze určit na dálku."]})
                result = advisor.start("mila", preview["review_id"], [], confirmed=True)
                self.assertTrue(result["compact"])
                self.assertEqual(result["summary"], "Nová přímá odpověď.")
                self.assertEqual(result["warning_signs"], ["Nové cvičné varování."])
                self.assertEqual(result["next_steps"], ["Původní cvičný krok."] if urgency == "today" else [])
                self.assertEqual(result["possibilities"], ["Příčinu nelze určit na dálku."] if urgency == "today" else [])

    def test_inventory_allows_review_of_verified_original_package_only(self):
        baseline = {"nazev": "Cvičné balení", "ucinna_latka": "Cvičná látka", "forma": "tablety",
                    "sila": "500 mg", "pro_koho": "", "nevhodne_pro_koho": "", "umisteni": "",
                    "expirace": "", "nutno_overit": "ano", "stav_obalu": "KRABICKA_FOTO", "zdroj": "",
                    "PIL_Source": "SÚKL · kód 0012345", "PIL_Match_Status": "overeno_sukl_dlp_pil",
                    "pouziti": "", "kategorie": "", "mnozstvi": "", "poznamky": "", "Search_Tags": "",
                    "jistota_cteni": "", "overeno_z_letaku": ""}
        cases = ({}, {"expirace": "2000-01-31"}, {"stav_obalu": "ZBYTKY_BEZ_KRABICKY"},
                 {"pro_koho": "Jana"}, {"PIL_Match_Status": "nejista_varianta_sukl"})
        rows = [SimpleNamespace(**(baseline | change)) for change in cases]
        with patch("app.health_advisor.load_active_domaci_leky", return_value=rows * 3):
            items, ready = _stock("Cvičný dotaz", "mila")
        self.assertTrue(ready)
        self.assertEqual(items[0]["expiry_state"], "unknown")
        self.assertEqual([item["can_confirm_package"] for item in items], [True, False, False, False, False] * 3)

    def test_medicine_requires_package_details_and_keeps_recommendations_bounded(self):
        for urgency, kind, expected in (("self_care", "home", "home"), ("self_care", "pharmacy", "pharmacy"),
                                        ("doctor", "doctor", "doctor"), ("doctor", "home", "home"),
                                        ("doctor", "pharmacy", "pharmacy"), ("today", "home", None),
                                        ("self_care", "doctor", None)):
            with self.subTest(urgency=urgency, kind=kind):
                requests = []
                candidate = {"kind": kind, "stock_ref": "L1", "name": "Zkušební", "strength": "500 mg", "code": "0012345"}
                stock = {"ref": "L1", "location": "Zásuvka", "can_confirm_package": True, "sukl_code": "0012345"}

                def model(prompt, schema, evidence):
                    requests.append(evidence)
                    if schema is ASSESSMENT:
                        return {**assessment(urgency, [candidate]),
                                "next_steps": ["Vezmi 2 tablety denně.", "Přeruš léčbu.", "Sleduj vývoj."]}
                    self.assertIn("Jsi Lékárník", prompt)
                    self.assertEqual(advisor.status("mila", preview["review_id"]),
                                     {"state": "running", "stage": "pharmacist"})
                    return {"options": [{"kind": kind, "code": "0099999", "suitable_to_discuss": True, "matches_symptom": True,
                                         "reason": "Neznámý kód.", "caution": "Ověř."},
                                        {"kind": kind, "code": "0012345", "suitable_to_discuss": True, "matches_symptom": True,
                                         "reason": "Důvod z letáku.", "caution": "Ověř vhodnost s odborníkem."}]}

                def product(proposal, home_item):
                    return {**proposal, "leaflet": "Cvičná příbalová informace.",
                            "location": home_item["location"] if home_item else ""}

                advisor = HealthAdvisor(model=model, inventory=lambda *args: ([stock], True), product=product,
                                        launcher=lambda work: work())
                inputs = {"question": "Mám mírnou bolest hlavy od včerejška.", "age": 46,
                          "medication": "Žádné", "risks": "Žádná"}
                preview = advisor.prepare(self.Archive(), "mila", inputs)
                result = advisor.start("mila", preview["review_id"], ["L1"], confirmed=True)
                self.assertEqual([row["kind"] for row in result["medicines"]], [expected] if expected else [])
                self.assertEqual(result["next_steps"], ["Sleduj vývoj."])
                self.assertEqual(requests[0]["reports_markdown"], "# Cvičné zprávy")
                self.assertNotIn("location", requests[0]["stock"][0])
                self.assertEqual(len(requests), 2 if expected else 1)
                if expected:
                    self.assertNotIn("leaflet", result["medicines"][0])
                    self.assertNotIn("location", requests[1]["possible_products"][0])
                    self.assertEqual(requests[1]["reports_markdown"], requests[0]["reports_markdown"])
                for missing in ({"medication": "Nevím"}, {"age": 16}, {}):
                    if not missing and expected != "home":
                        continue
                    preview = advisor.prepare(self.Archive(), "mila", {**inputs, **missing})
                    result = advisor.start("mila", preview["review_id"], [], confirmed=True)
                    if missing:
                        self.assertEqual(result["medicines"], [])
                    else:
                        self.assertTrue(result["medicines"][0]["verify_package"])

    def test_explicit_medicine_question_can_be_referred_to_pharmacist_for_candidates(self):
        from app.health_advisor import SELECTION, VERIFICATION
        roles = []

        def model(prompt, schema, evidence):
            roles.append(schema)
            if schema is ASSESSMENT:
                return assessment("self_care", [], medicine_requested=True)
            if schema is SELECTION:
                self.assertEqual(evidence["allowed_candidate_kinds"], ["home", "pharmacy"])
                return {"candidates": [{"kind": "pharmacy", "stock_ref": "", "name": "Cvičný",
                                        "strength": "500 mg", "form": "tablety", "code": ""}]}
            return {"options": [{"kind": "pharmacy", "code": "0012345", "suitable_to_discuss": True, "matches_symptom": True,
                                "reason": "Důvod z letáku.", "caution": "Ověř vhodnost s lékárníkem."}]}

        def product(proposal, home_item):
            return {**proposal, "code": "0012345", "leaflet": "Cvičná příbalová informace."}

        advisor = HealthAdvisor(model=model, inventory=lambda *args: ([], True), product=product,
                                launcher=lambda work: work())
        prepared = advisor.prepare(self.Archive(), "mila", {
            "question": "Je na mírné potíže vhodný nějaký lék?", "age": 46, "medication": "Žádné", "risks": "Žádná"})
        result = advisor.start("mila", prepared["review_id"], [], confirmed=True)
        self.assertEqual(roles, [ASSESSMENT, SELECTION, VERIFICATION])
        self.assertEqual([item["kind"] for item in result["medicines"]], ["pharmacy"])

    def test_follow_up_displays_inventory_even_when_clinical_suitability_is_unconfirmed(self):
        candidate = {"kind": "home", "stock_ref": "L1", "name": "", "strength": "", "form": "", "code": ""}
        stock = {"ref": "L1", "location": "Zásuvka", "can_confirm_package": True, "sukl_code": "0012345"}

        def model(prompt, schema, evidence):
            if schema is ASSESSMENT:
                self.assertEqual(evidence["user_context"], ["Máme doma nějaký lék na bolest?"])
                return {**assessment("self_care", [candidate], medicine_requested=True), "summary": "Máte vhodný lék.",
                        "next_steps": ["Použijte uvedenou možnost."]}
            return {"options": [{"kind": "home", "code": "0012345", "suitable_to_discuss": False,
                                "matches_symptom": True, "reason": "Vhodnost nelze ověřit kvůli možné interakci.",
                                "caution": "Prober kombinaci s lékárníkem."}]}

        def product(proposal, home_item):
            return {"kind": "home", "code": home_item["sukl_code"], "name": "Cvičné balení",
                    "leaflet": "Cvičná příbalová informace.", "location": home_item["location"]}

        advisor = HealthAdvisor(model=model, inventory=lambda *args: ([stock], True), product=product,
                                launcher=lambda work: work())
        prepared = advisor.prepare(self.Archive(), "mila", {
            "question": "Který?", "history": ["Máme doma nějaký lék na bolest?"],
            "age": 46, "medication": "Cvičný lék", "risks": "Žádné"})
        result = advisor.start("mila", prepared["review_id"], [], confirmed=True)
        self.assertEqual(result["summary"], "")
        self.assertEqual(result["next_steps"], [])
        self.assertEqual(result["possibilities"], [])
        row, = result["medicines"]
        self.assertEqual(row["name"], "Cvičné balení")
        self.assertTrue(row["inventory_only"])

    def test_same_verified_product_is_shown_once_when_home_and_pharmacy_match(self):
        candidates = [{"kind": kind, "stock_ref": "L1" if kind == "home" else "", "code": "0012345"}
                      for kind in ("home", "pharmacy")]
        stock = {"ref": "L1", "location": "Zásuvka", "can_confirm_package": True, "sukl_code": "0012345"}
        def model(prompt, schema, evidence):
            if schema is ASSESSMENT:
                return assessment("self_care", candidates, medicine_requested=True)
            return {"options": [{"kind": item["kind"], "code": item["code"], "suitable_to_discuss": True, "matches_symptom": True,
                                "matches_symptom": True, "reason": "Indikace v letáku.", "caution": "Ověř obal."}
                                for item in candidates]}
        advisor = HealthAdvisor(model=model, inventory=lambda *args: ([stock], True),
                                product=lambda candidate, home: {**candidate, "leaflet": "Cvičný leták"},
                                launcher=lambda work: work())
        prepared = advisor.prepare(self.Archive(), "mila", {
            "question": "Jaký lék?", "age": 46, "medication": "Žádné", "risks": "Žádná"})
        result = advisor.start("mila", prepared["review_id"], [], confirmed=True)
        row, = result["medicines"]
        self.assertEqual(row["kind"], "home")
        self.assertTrue(row["also_pharmacy"])

    def test_toothache_keeps_dentist_advice_and_checks_local_and_pharmacy_options(self):
        from app.health_advisor import SELECTION
        rows = [
            {"ref": "L1", "name": "Cvičné domácí balení", "form": "potahované tablety",
             "location": "Zásuvka", "inventory_category": "bolest", "can_confirm_package": True,
             "sukl_code": "0012345"},
            {"ref": "L2", "name": "Cvičný gel", "form": "gel", "location": "",
             "inventory_category": "bolest", "can_confirm_package": False},
            {"ref": "L3", "name": "Prošlé cvičné balení", "form": "tablety", "location": "",
             "inventory_category": "bolest", "can_confirm_package": False, "expiry_state": "expired"},
        ]
        for fallback_option, expected in (("pharmacy", ["pharmacy", "home"]),
                                          ("doctor", ["doctor", "home"]),
                                          (None, ["home"])):
            with self.subTest(fallback_option=fallback_option):
                def model(prompt, schema, evidence):
                    if schema is ASSESSMENT:
                        return {**assessment("doctor", [{"kind": "home", "stock_ref": "L1"}], medicine_requested=True),
                                "summary": "Máte vhodný lék.",
                                "next_steps": ["Domluv se se zubařem."]}
                    if schema is SELECTION:
                        self.assertEqual(evidence["allowed_candidate_kinds"], ["doctor", "home", "pharmacy"])
                        return {"candidates": [{"kind": fallback_option, "code": "0012346"}] if fallback_option else []}
                    return {"options": [
                        {"kind": product["kind"], "code": product["code"], "matches_symptom": True,
                         "suitable_to_discuss": product["kind"] != "home",
                         "reason": "Cvičné posouzení.", "caution": "Prober s odborníkem."}
                        for product in evidence["possible_products"]]}

                def product(candidate, home):
                    return {**candidate, "code": home["sukl_code"] if home else candidate["code"],
                            "name": home["name"] if home else "Cvičná alternativa",
                            "leaflet": "Cvičná příbalová informace."}

                advisor = HealthAdvisor(model=model, inventory=lambda *args: (rows, True), product=product,
                                        launcher=lambda work: work())
                prepared = advisor.prepare(self.Archive(), "mila", {
                    "question": "Bolí mě zub. Máme na to něco v lékárně?",
                    "age": 46, "medication": "Žádné", "risks": "Žádná"})
                result = advisor.start("mila", prepared["review_id"], [], confirmed=True)
                self.assertEqual(result["action"], "Domluv se s lékařem")
                self.assertEqual(result["next_steps"], ["Domluv se se zubařem."])
                self.assertEqual(result["summary"], "")
                self.assertEqual([item["kind"] for item in result["medicines"]], expected)
                self.assertTrue(result["medicines"][-1]["inventory_only"])
                self.assertEqual(result["inventory_matches"], [])

                # The inventory stays informative even when medication details are missing.
                incomplete = advisor.prepare(self.Archive(), "mila", {
                    "question": "Bolí mě zub. Máme na to něco v lékárně?", "age": 46})
                result = advisor.start("mila", incomplete["review_id"], [], confirmed=True)
                self.assertFalse(result["medicines"])
                self.assertEqual([row["name"] for row in result["inventory_matches"]], ["Cvičné domácí balení"])
                self.assertIn("alergie", result["medicine_notice"])

    def test_colloquial_home_medicine_request_lists_stock_when_sukl_lookup_fails(self):
        from app.health_advisor import SELECTION

        question = ("Bolí mě zub, zřejmě zánět. Mám si vzít nějaký prášek z naší domácí lékárny? "
                    "Co bys doporučil?")
        rows = [{"ref": "L1", "name": "Cvičné domácí balení", "inventory_category": "bolest",
                 "location": "Zásuvka", "form": "tablety", "can_confirm_package": False}]
        for query, recognized_by_model in (
            (question, True), ("Bolí mě zub. Co máme po ruce?", True), (question, False)
        ):
            with self.subTest(question=query):
                roles = []

                def model(prompt, schema, evidence):
                    roles.append(schema)
                    if schema is ASSESSMENT:
                        self.assertNotIn("medicine_question", evidence)
                        return assessment("doctor", medicine_requested=recognized_by_model)
                    self.assertTrue(evidence["assessment"]["medicine_requested"])
                    return {"candidates": []}

                advisor = HealthAdvisor(model=model, inventory=lambda *args: (rows, True),
                                        product=lambda *args: None, launcher=lambda work: work())
                preview = advisor.prepare(self.Archive(), "mila", {
                    "question": query, "age": 46, "medication": "Žádné", "risks": "Žádná"})
                result = advisor.start("mila", preview["review_id"], [], confirmed=True)
                self.assertEqual(roles, [ASSESSMENT, SELECTION] if recognized_by_model else [ASSESSMENT])
                self.assertFalse(result["medicines"])
                if recognized_by_model:
                    self.assertEqual(result["inventory_matches"][0]["name"], "Cvičné domácí balení")
                    self.assertIn("příbalovou informaci", result["inventory_matches"][0]["checks"])
                else:
                    self.assertNotIn("inventory_matches", result)
                    self.assertEqual(result["medicine_notice"], "")

    def test_sukl_registration_strength_and_leaflet_all_gate_option(self):
        class Response(BytesIO):
            def __init__(self, value, url):
                super().__init__(value)
                self.url = url

            def geturl(self):
                return self.url

        candidate = {"kind": "pharmacy", "name": "ZKUŠEBNÍ", "strength": "500 mg", "code": "0012345"}
        official = {"kodSUKL": "0012345", "nazev": "ZKUŠEBNÍ", "sila": "500MG",
                    "stavRegistraceKod": "R", "zpusobVydejeKod": "V"}

        def opener(url, *, timeout):
            content = b"%PDF-1.6" if url.endswith("/pil") else json.dumps(official).encode()
            return Response(content, url)

        with patch("app.lekarna.sukl_advice._leaflet_text", return_value="Cvičný leták.") as extract:
            self.assertEqual(verified_product(candidate, opener=opener)["code"], "0012345")
            self.assertIsNone(verified_product({**candidate, "strength": "125 mg"}, opener=opener))
            self.assertIsNone(verified_product({**candidate, "kind": "doctor"}, opener=opener))
            official["zpusobVydejeKod"] = "R"
            self.assertEqual(verified_product({**candidate, "kind": "doctor"}, opener=opener)["kind"], "doctor")
            official["stavRegistraceKod"] = "Z"
            self.assertIsNone(verified_product({**candidate, "kind": "doctor"}, opener=opener))
            self.assertEqual(extract.call_count, 2)

    def test_sukl_code_lookup_disambiguates_form_and_dispensing(self):
        baseline = {"NAZEV": "ZKUŠEBNÍ", "SILA": "500MG", "REG": "R", "VYDEJ": "F",
                    "FORMA": "TBL NOB", "CESTA": "POR", "KOD_SUKL": "0012345"}
        items = [baseline, {**baseline, "FORMA": "SUP", "CESTA": "RCT", "KOD_SUKL": "0012346"},
                 {**baseline, "VYDEJ": "R", "KOD_SUKL": "0012347"}]
        with patch("app.lekarna.sukl_dlp._read_csv_from_zip", return_value=items):
            def codes(form, dispensing):
                return exact_product_codes("Zkušební", "500 mg", form, dispensing=dispensing,
                                           dlp_zip_path=Path("synthetic.zip"))

            self.assertEqual(codes("", {"F", "V"}), [])
            self.assertEqual(codes("tablety", {"F", "V"}), ["0012345"])
            self.assertEqual(codes("tablety", {"R"}), ["0012347"])

    def test_sore_throat_returns_stock_facts_even_if_no_product_verifies(self):
        rows = [{"ref": "L1", "name": "Cvičné pastilky", "form": "pastilky", "location": "Police A",
                 "inventory_category": "bolest_krku", "can_confirm_package": False},
                {"ref": "L2", "name": "Cvičné kapky", "form": "kapky", "location": "Police B",
                 "inventory_category": "oci", "can_confirm_package": False}]
        advisor = HealthAdvisor(model=lambda prompt, schema, evidence: assessment("self_care", [], medicine_requested=True),
                                inventory=lambda *args: (rows, True), launcher=lambda go: go())
        prepared = advisor.prepare(self.Archive(), "mila", {
            "question": "Pálí mě v krku. Máme něco v lékárně?",
            "age": 46, "medication": "Žádné", "risks": "Žádná"})
        result = advisor.start("mila", prepared["review_id"], [], confirmed=True)
        self.assertEqual(result["medicines"], [])
        self.assertEqual([row["name"] for row in result["inventory_matches"]], ["Cvičné pastilky"])

    def test_model_can_name_relevant_home_stock_with_missing_details(self):
        rows = [
            {"ref": "L1", "name": "Cvičné neúplné balení", "location": "Zásuvka",
             "can_confirm_package": False, "expiry_state": "unknown"},
            {"ref": "L2", "name": "Prošlé cvičné balení", "location": "Zásuvka",
             "can_confirm_package": False, "expiry_state": "expired"},
        ]

        def model(prompt, schema, evidence):
            self.assertEqual(evidence["reports_markdown"], "# Cvičné zprávy")
            return {**assessment("doctor", medicine_requested=True), "inventory_refs": ["L1", "L2", "L3"]}

        advisor = HealthAdvisor(model=model, inventory=lambda *args: (rows, True),
                                product=lambda *args: self.fail("Neověřená položka má zůstat jen v evidenci."),
                                launcher=lambda work: work())
        preview = advisor.prepare(self.Archive(), "mila", {"question": "Máme v lékárně lék na potíže?"})
        result = advisor.start("mila", preview["review_id"], [], confirmed=True)
        self.assertFalse(result["medicines"])
        row, = result["inventory_matches"]
        self.assertEqual(row["name"], "Cvičné neúplné balení")
        self.assertEqual(row["location"], "Zásuvka")
        self.assertIn("sílu na původním balení", row["checks"])
        self.assertIn("expiraci", row["checks"])
        self.assertIn("příbalovou informaci", row["checks"])

    def test_sukl_lookup_resolves_lozenges_and_keeps_spray_routes_distinct(self):
        from app.lekarna.sukl_dlp import matches_product_form
        self.assertTrue(matches_product_form("tvrdé pastilky", "PAS", ""))
        self.assertFalse(matches_product_form("pastilky", "TBL NOB", ""))
        self.assertTrue(matches_product_form("sprej do krku", "ORM SPR SOL", ""))
        self.assertFalse(matches_product_form("sprej do krku", "NAS SPR SOL", ""))
        self.assertFalse(matches_product_form("ORM SPR SOL", "NAS SPR SOL", ""))
        self.assertTrue(matches_product_form("nosní sprej", "NAS SPR SOL", ""))

class PharmacistCaseTests(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.saved = {"age": 46, "medication": "žádné", "risks": "žádné"}
        self.archive = SimpleNamespace(advisor_profile=lambda p: dict(self.saved),
                                       advisor_snapshot=lambda p: ("Cvičný úplný přepis", []))
        self.stock = [dict(ref="L" + str(i), name="Ukázka", strength=strength, form="tablety",
                           location="Skrytá police " + str(i), can_confirm_package=True,
                           sukl_code=code, expiry_state="unknown", photo=True)
                      for i, (strength, code) in enumerate([("50 mg", "0012345"), ("50 mg", "0012345"),
                                                            ("125 mg", "0012346")], 1)]
        self.payload = {"question": "Co máme doma?", "mode": "pharmacist"}
        self.advisor = HealthAdvisor(model=self.model, inventory=lambda *args: (self.stock, True),
                                     product=self.product, launcher=lambda work: work())

    def product(self, candidate, home):
        return {"code": home["sukl_code"] if home else "0012345", "kind": candidate["kind"],
                "name": (home or candidate)["name"], "leaflet": "Cvičný leták", "location": "Skrytá police"}

    def model(self, prompt, schema, data):
        self.calls.append((schema, data))
        self.assertNotIn("Skrytá police", json.dumps(data, ensure_ascii=False))
        self.assertEqual(data["reports_markdown"], "Cvičný úplný přepis")
        if schema is ASSESSMENT:
            return {**assessment("self_care", [{"kind": "home", "stock_ref": ref} for ref in ("L2", "L1")],
                                 medicine_requested=True), "inventory_refs": ["L1", "L2", "L3"]}
        if schema is PRODUCT_CHECK:
            return {"findings": ["Cvičná shoda.", "Vezmi 2 tablety denně."],
                    "uncertainty": "Cvičná nejistota.", "questions": []}
        self.assertIs(schema, VERIFICATION)
        return {"options": [{"kind": "home", "code": "0012345", "matches_symptom": True,
                             "suitable_to_discuss": True, "reason": "Cvičný důvod.", "caution": "Výhrada."}]}

    def turn(self, **fields):
        review = self.advisor.prepare(self.archive, "mila", {**self.payload, **fields})
        self.assertNotIn("stock", review)
        key = review["review_id"]
        response = self.advisor.start("mila", key, [], confirmed=True)
        self.assertEqual(response["state"], "done")
        return key, response

    def test_case_keeps_rendered_order_and_confirmation_per_box(self):
        key, first = self.turn()
        self.assertEqual([row["ref"] for row in first["medicines"]], ["L2", "L1"])
        self.assertEqual([row["strength"] for row in first["inventory_matches"]], ["125 mg"])
        follow = dict(question="A ten druhý?", previous_review_id=key, package={
            "ref": "L1", "confirmed": True, "expiry": "12/2099"})
        for change in ({"ref": "L9"}, {"confirmed": False}, {"expiry": "04/2000"}, {"expiry": "nevím"}):
            with self.assertRaises(ValueError):
                self.turn(**{**follow, "package": {**follow["package"], **change}})
        with self.assertRaises(ValueError):
            self.advisor.prepare(self.archive, "jana", {**self.payload, **follow})
        with self.assertRaises(ValueError):
            self.turn(mode="advisor", previous_review_id=key)
        next_key, second = self.turn(**follow)
        self.assertEqual(len(self.calls), 4)
        context = self.calls[-2][1]["user_context"][0]
        self.assertLess(context.index("1. L2"), context.index("2. L1"))
        self.assertIn("125 mg", context)
        self.assertIn("Výhrada.", context)
        self.assertEqual([row["verify_package"] for row in second["medicines"]], [True, False])
        self.assertNotIn("package_confirmed", self.stock[0])
        _, later = self.turn(previous_review_id=next_key)
        self.assertFalse(later["medicines"][1]["verify_package"])
        _, fresh = self.turn()
        self.assertTrue(fresh["medicines"][1]["verify_package"])
        self.assertFalse(self.calls[-2][1]["user_context"])

    def test_pending_question_cannot_send_stale_profile_or_stock(self):
        for row, key in ((self.saved, "medication"), (self.stock[0], "strength")):
            preview = self.advisor.prepare(self.archive, "mila", self.payload)
            row[key] = "změna"
            with self.assertRaisesRegex(ValueError, "Připrav"):
                self.advisor.start("mila", preview["review_id"], [], confirmed=True)
        self.assertFalse(self.calls)

    def test_two_calls_at_most_and_no_partial_combination(self):
        products = [{"name": name, "form": "tablety", "strength": "50 mg"} for name in ("První", "Druhý")]
        key, response = self.turn(products=products)
        self.assertEqual([s for s, _ in self.calls], [ASSESSMENT, PRODUCT_CHECK])
        self.assertIn("Cvičná shoda", response["medicine_notice"])
        self.assertNotIn("Vezmi", response["medicine_notice"])
        self.assertNotIn("leaflet", response["medicines"][0])
        self.assertEqual(self.advisor.start("mila", key, [], confirmed=True), response)
        self.assertEqual(len(self.calls), 2)
        self.advisor.product = lambda c, h: None if c["name"] == "Druhý" else self.product(c, h)
        _, blocked = self.turn(products=products)
        self.assertFalse(blocked["medicines"])
        self.assertIn("Přípravek 2", blocked["excluded"][0])
        self.assertEqual(len(self.calls), 3)
        self.saved["medication"] = "nevím"
        _, missing = self.turn(products=products)
        self.assertIn("aktuální léky", missing["medicine_notice"])
        self.assertNotIn("alergie", missing["medicine_notice"])
        self.assertEqual(len(self.calls), 4)

    def test_label_expiry_rejects_batch_dates_and_ambiguity(self):
        self.assertEqual(label_expiry("LOT 10/2034 EXP 09.2032"), "09/2032")
        self.assertEqual(label_expiry("LOT 10/2034"), "")
        self.assertEqual(label_expiry("EXP 10/2034 EXP 11/2034"), "")
        self.assertEqual(label_expiry("EXP 31.01.2034"), "")

    def test_mismatch_and_decimal_strength_never_pass_home_check(self):
        class Fake(BytesIO):
            def geturl(self):
                return self.url

        def opener(url, *, timeout):
            official = {"kodSUKL": "0012345", "nazev": "UKÁZKA", "sila": "15MG", "lekovaFormaKod": "TBL NOB",
                        "stavRegistraceKod": "R", "zpusobVydejeKod": "F"}
            response = Fake(b"%PDF-1.6" if url.endswith("/pil") else json.dumps(official).encode())
            response.url = url
            return response

        good = dict(self.stock[0], strength="15 mg")
        with patch("app.lekarna.sukl_advice._leaflet_text", return_value="Cvičný leták."):
            self.assertTrue(verified_product({"kind": "home"}, good, opener=opener))
            for change in ({"strength": "1,5 mg"}, {"strength": "125 mg"}, {"form": "sirup"}, {"name": "Jiný"}):
                self.assertIsNone(verified_product({"kind": "home"}, {**good, **change}, opener=opener))
