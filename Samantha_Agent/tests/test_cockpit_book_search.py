import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlencode
from urllib.request import urlopen

from app import article_archive, cockpit


class CockpitBookSearchTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.book = article_archive.archive_book_entry(
            title="Ztracená cesta | Tichá řeka", author="Věra Černá",
            summary="Úvod. " * 120 + "Podzimní mlha nad údolím.",
            location="Police vlevo", publication_year="1998", isbn="9781234567897",
            tags=["poklady"], archive_root=self.root,
        )["item"]
        article_archive.archive_book_entry(
            title="Mlžná rána", author="Jan Modrý", summary="Cesta k přístavu.",
            location="Dílna", archive_root=self.root,
        )
        handler = cockpit.CockpitServer(port=0).make_handler()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        thread = threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True)
        thread.start()
        self.addCleanup(thread.join, 2)
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def search(self, query, *, category="books", **params):
        url = f"http://127.0.0.1:{self.server.server_port}/api/library/search?"
        url += urlencode({"q": query, "category": category, **params})
        def local_search(**kwargs):
            return article_archive.search_articles(archive_root=self.root, **kwargs)
        with patch.object(cockpit, "search_articles", side_effect=local_search):
            with urlopen(url, timeout=5) as response:
                return json.load(response)

    def test_default_requires_all_terms_in_title_or_author_without_reading_annotations(self):
        with patch.object(article_archive, "_book_annotation", side_effect=AssertionError):
            for query in ("cesta", "TICHA reka", "cerna", "cesta Věra", "ČERNÁ ztracena"):
                result = self.search(query)
                self.assertEqual([item["id"] for item in result["items"]], [self.book["id"]])
                self.assertEqual(result["items"][0]["snippet"], "")
            self.assertEqual(self.search("cesta modry")["count"], 0)
            self.assertEqual(self.search("podzimni")["count"], 0)
            self.assertEqual(self.search("mlha", fulltext="0")["count"], 0)

    def test_fulltext_adds_only_annotations_and_preserves_filters(self):
        result = self.search("cerna podzimni", fulltext="1")
        self.assertEqual(result["count"], 1)
        self.assertIn("Podzimní mlha", result["items"][0]["snippet"])
        self.assertEqual(self.search("cesta modry", fulltext="1")["count"], 1)
        self.assertEqual(self.search("cesta", fulltext="1", read_state="to_read")["count"], 0)
        ranked = self.search("cesta", fulltext="1", limit=1)
        self.assertEqual(ranked["count"], 2)
        self.assertEqual([item["id"] for item in ranked["items"]], [self.book["id"]])
        for word in ("police", "1998", "9781234567897", "poklady", "domácí"):
            for mode in ("0", "1"):
                self.assertEqual(self.search(word, fulltext=mode)["count"], 0, (word, mode))
        self.assertEqual(self.search("police", category="all")["count"], 1)
