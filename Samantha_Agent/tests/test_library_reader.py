from __future__ import annotations

import base64
from datetime import datetime, timezone
from functools import partial
from http.client import HTTPConnection
from http.server import HTTPServer
from io import BytesIO
from pathlib import Path
import plistlib
import subprocess
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.error import URLError

from PIL import Image

from app import article_archive as archive, cockpit, library_reader as reader


URL = "https://example.test/clanek/#cast-%C4%8Dty%C5%99i"
TEXT = "Zkušební odstavec o kosatkách s háčky, čárkami a dostatečně dlouhým textem."
RICH = f"""<article><h1>Nadpis &amp; věda</h1><p>{TEXT}</p>
<h2>Výsledky</h2><p>Viz <a href="/reference">zdroj</a>.</p>
<img src="safari-reader://example.test/foto.png" alt="Popis"><figcaption>Fotografie moře</figcaption>
<ul><li>První</li><li>Druhý</li></ul></article>"""


def safari(body=RICH, url=URL.split("#")[0]):
    photo = BytesIO()
    Image.new("RGB", (36, 30), "blue").save(photo, format="PNG")
    payload = {
        "WebMainResource": {"WebResourceURL": url, "WebResourceData": body.encode()},
        "WebSubresources": [
            {
                "WebResourceURL": "https://example.test/foto.png",
                "WebResourceMIMEType": "image/png",
                "WebResourceData": photo.getvalue(),
            }
        ],
    }
    return base64.b64encode(plistlib.dumps(payload, fmt=plistlib.FMT_BINARY)).decode()


class ReaderTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        guard = patch.object(archive, "fetch_url", side_effect=AssertionError("unexpected network request"))
        guard.start()
        self.addCleanup(guard.stop)

    def store(self, draft, **kwargs):
        return reader.save(
            draft["url"],
            draft["markup"],
            kwargs.get("title", draft["title"]),
            "science",
            ["pokus"],
            archive_root=self.root,
        )["item"]

    def files(self):
        return {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}

    def test_safari_archive_paste_and_combination(self):
        paste = reader.prepare(URL, markup=RICH)
        self.assertEqual((paste["images"], paste["missing"]), (0, 1))
        file = reader.prepare("", webarchive=safari())
        self.assertEqual(file["url"], URL.split("#")[0])
        self.assertEqual((file["images"], file["missing"]), (1, 0))
        draft = reader.prepare(URL, markup=RICH, webarchive=safari("<main>Jiné tělo</main>"))
        self.assertEqual(draft["url"], URL)
        self.assertEqual((draft["images"], draft["missing"], draft["links"]), (1, 0, 1))
        self.assertIn('src="data:image/jpeg;base64,', draft["markup"])
        self.assertIn("<figcaption>Fotografie moře</figcaption>", draft["markup"])
        self.assertNotIn("Jiné tělo", draft["text"])
        self.assertEqual(self.files(), {})
        item = self.store(draft)
        self.assertEqual(item["source_type"], "url")
        self.assertEqual(item["source_url"], URL)
        self.assertEqual(item["category"], "science")
        self.assertIn("pokus", item["tags"])
        self.assertEqual(archive.search_articles(query="kosatkách", archive_root=self.root)["count"], 1)
        self.assertEqual(archive.read_article_text(item["id"], self.root), draft["text"])
        page = reader.page(item["id"], archive_root=self.root)
        for tag in (
            "<h1>Nadpis &amp; věda</h1>",
            "<h2>Výsledky</h2>",
            "<ul>",
            'href="https://example.test/reference"',
            URL,
            "<img ",
            "Fotografie moře",
            "Content-Security-Policy",
        ):
            self.assertIn(tag, page)
        self.assertEqual(page.count("<img "), 1)
        self.assertEqual(page.count("<h1>"), 1)

    def test_national_geographic_file_filters_publisher_shell(self):
        url = "https://www.nationalgeographic.cz/example/"
        body = f"""<main><h1>Nadpis</h1><p class="js-article-perex">Úvod</p>
        <section class="article-body"><p>{TEXT} {TEXT}</p><div class="content-box-wrap">Reklama</div>
        <h2>Studie</h2><img src="/missing.jpg" alt="Nákres"></section><p>Další zprávy</p></main>"""
        d = reader.prepare("", webarchive=safari(body, url))
        self.assertEqual(d["title"], "Nadpis")
        self.assertEqual(d["missing"], 1)
        for part in ["Úvod", "Studie", "Nákres", TEXT]:
            self.assertIn(part, d["text"])
        for part in ["Reklama", "Další zprávy"]:
            self.assertNotIn(part, d["text"])

    def test_html_is_passive_and_save_rechecks_snapshot(self):
        body = f"""<article><h1>Test</h1><script>alert(1)</script><style>body{{}}</style><aside>Reklama</aside>
        <iframe src="/api/evil"></iframe><form>Formulář</form><p>{TEXT}</p>
        <img src="https://example.test/tracker" hidden><p onclick="alert(2)"><a href="javascript:alert(3)">A</a>
        <a href="file:///tmp/x">B</a><a href="https://user:pass@example.test">C</a>
        <a href="/ok?a=1&amp;b=2">odkaz</a></p><p>&lt;script&gt;</p></article>"""
        d = reader.prepare(URL, markup=body)
        self.assertEqual(d["links"], 1)
        self.assertEqual(d["images"] + d["missing"], 0)
        d["markup"] = d["markup"].replace("</article>", "<script>alert(4)</script></article>")
        item = self.store(d, title='A <script> & "B"')
        for s in (
            d["text"],
            reader.page(item["id"], archive_root=self.root),
            next(self.root.rglob("source.html")).read_text(),
        ):
            for bad in [
                "alert(",
                "javascript:",
                "file:///tmp",
                "<iframe",
                "tracker",
                "Reklama",
                "Formulář",
                "user:pass",
                "onclick",
            ]:
                self.assertNotIn(bad, s)
        self.assertIn('href="https://example.test/ok?a=1&amp;b=2"', d["markup"])
        self.assertNotIn("<script>", reader.page(item["id"], archive_root=self.root))

    def test_invalid_input_never_falls_back_to_download(self):
        for data in (
            {"reader": None},
            {"reader": False},
            {"reader": "x"},
            {"reader": "save", "markup": RICH},
            {"reader": "preview", "plain": {}},
            {"reader": "preview", "markup": "<h1>Nic</h1>"},
            {"reader": "preview", "markup": "<title>Just a moment...</title>" + RICH},
            {"reader": "preview", "webarchive": "garbage"},
            {"reader": "preview", "webarchive": safari(url="https://other.test/")},
            {"reader": "preview", "webarchive": safari("<p>žádný článek</p>")},
        ):
            self.assertFalse(cockpit.library_archive_url_action({"url": URL, **data})["ok"])
        self.assertEqual(self.files(), {})
        with patch.object(
            cockpit, "archive_url", side_effect=URLError("curl: (56) The requested URL returned error: 403")
        ):
            result = cockpit.library_archive_url_action({"url": URL})
            self.assertEqual(result["error"], "reader_required")
        for bad in (
            "file:///tmp/secret",
            "https://user@domain.test/path",
            "data:text/html,test",
            "https://[broken",
        ):
            with self.assertRaises(ValueError):
                reader.prepare(bad, plain=TEXT)

    def test_source_fragment_and_adjacent_links(self):
        body = f'<p>{TEXT}</p><a href="#a">První</a><a href="#b">Druhý</a>'
        d = reader.prepare(URL, markup=body)
        self.assertIn("První Druhý", d["text"])
        self.assertEqual(d["links"], 2)
        first = self.store(d)
        before = self.files()
        with self.assertRaisesRegex(ValueError, "už byl"):
            self.store(d, title="Nový název")
        self.assertEqual(before, self.files())
        second = self.store(reader.prepare(URL + "-b", markup=body))
        self.assertNotEqual(first["id"], second["id"])

    def test_recover_exact_interrupted_create_only(self):
        d = reader.prepare(URL, plain=TEXT)
        with patch.object(archive, "atomic_write_text", side_effect=OSError("test")):
            with self.assertRaises(OSError):
                self.store(d)
        before = self.files()
        with self.assertRaisesRegex(ValueError, "neúplný"):
            self.store(reader.prepare(URL, plain=TEXT + " jiný"))
        self.assertEqual(before, self.files())
        self.store(d)
        self.assertEqual(len(archive.load_article_registry(self.root)), 1)

    def test_edits_take_priority_and_search_uses_new_text(self):
        d = reader.prepare(URL, webarchive=safari())
        item = self.store(d)
        new = "Vlastní verze\nVýsledky\nDalší věta"
        archive.update_article(
            article_id=item["id"], title="Oprava", text=new, category="science", archive_root=self.root
        )
        before = self.files()
        page = reader.page(item["id"], archive_root=self.root)
        self.assertIn("Vlastní verze", page)
        self.assertIn("<h2>Výsledky</h2>", page)
        self.assertNotIn("kosatkách", page)
        self.assertNotIn('href="https://example.test/reference"', page)
        self.assertEqual(page.count("<img "), 1)
        self.assertEqual(self.files(), before)

    def test_legacy_html_only_decorates_matching_lines(self):
        source = '<main><script>neukazovat</script><h2>Podnadpis</h2><p>Starý text</p><p><a href="/b">Zdroj</a></p></main>'
        old = archive.write_article_archive(
            source_url=URL,
            html_bytes=source.encode(),
            article=archive.ExtractedArticle("Titulek", "Podnadpis\nÚprava\nZdroj", URL.split("#")[0]),
            now=datetime.now(timezone.utc),
            archive_root=self.root,
            category="other",
            tags=[],
        )
        before = self.files()
        result = reader.page(old["id"], archive_root=self.root)
        for part in ("<h2>Podnadpis</h2>", "Úprava", 'href="https://example.test/b"', URL):
            self.assertIn(part, result)
        for part in ("Starý text", "neukazovat"):
            self.assertNotIn(part, result)
        self.assertEqual(before, self.files())
        archived = self.store(reader.prepare(URL, plain=TEXT))
        self.assertNotEqual(old["id"], archived["id"])
        self.assertTrue(
            (self.root / "registry.jsonl").read_bytes().startswith(before[self.root / "registry.jsonl"])
        )

    def test_read_route_and_non_web_entries(self):
        other = archive.archive_text_entry(title="Test", text=TEXT, archive_root=self.root)["item"]
        d = reader.prepare(URL, plain=TEXT)
        with patch.object(reader, "save", partial(reader.save, archive_root=self.root)):
            saved = cockpit.library_archive_url_action(
                {"reader": "save", "url": URL, "markup": d["markup"], "title": "Test", "tags": "moře, voda"}
            )
        self.assertTrue(saved["ok"])
        self.assertEqual(list(saved["item"]["tags"]), ["moře", "voda"])
        with (
            patch.object(reader, "page", partial(reader.page, archive_root=self.root)),
            HTTPServer(("127.0.0.1", 0), cockpit.CockpitServer(port=0).make_handler()) as server,
        ):
            for article_id, status in [(saved["item"]["id"], 200), (other["id"], 404), ("missing", 404)]:
                t = threading.Thread(target=server.handle_request, daemon=True)
                t.start()
                client = HTTPConnection(*server.server_address, timeout=5)
                try:
                    client.request("GET", "/library/read?id=" + article_id)
                    response = client.getresponse()
                    content = response.read().decode()
                    self.assertEqual(response.status, status)
                    self.assertIn("no-store", response.getheader("Cache-Control"))
                    if status == 200:
                        self.assertIn(TEXT, content)
                finally:
                    client.close()
                    t.join(5)

    def test_reader_preserves_emphasis_scientific_units_and_link_boundaries(self):
        body = (
            f'<p>{TEXT}</p><p><a href="/ref"><b>První</b> <i>studie</i></a> CO<sub>2</sub> km<sup>2</sup></p>'
        )
        draft = reader.prepare(URL, markup=body)
        self.assertEqual(draft["links"], 1)
        item = self.store(draft)
        page = reader.page(item["id"], archive_root=self.root)
        self.assertIn("<strong>První</strong> <em>studie</em></a> CO<sub>2</sub> km<sup>2</sup>", page)

    def test_reader_photos_follow_caption_after_an_edit(self):
        draft = reader.prepare(URL, webarchive=safari())
        item = self.store(draft)
        archive.update_article(
            article_id=item["id"],
            title="Změna",
            text=draft["text"].replace(TEXT, "Nový text"),
            category="science",
            archive_root=self.root,
        )
        page = reader.page(item["id"], archive_root=self.root)
        self.assertLess(page.index("<img "), page.index("<figcaption>Fotografie moře"))
        self.assertEqual(page.count("<img "), 1)

    def test_frontend(self):
        from scripts.cockpit_quality_gate import node_binary

        result = subprocess.run(
            [node_binary(), str(Path(__file__).with_name("library_reader.test.cjs"))],
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
