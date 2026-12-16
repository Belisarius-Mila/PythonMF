import json
import multiprocessing
import os
from pathlib import Path
import tempfile
import subprocess
import threading
import unittest
from unittest.mock import Mock, patch
from urllib.parse import urlparse

from app import article_archive as archive
from app import book_inventory as books
from app import cockpit_book_inventory as routes
from app.book_isbn_lookup import BookIsbnNotFoundError, lookup_book_preview, lookup_book_by_isbn


def crash_before_registry(root, payload):
    with patch.object(archive, "update_registry", side_effect=lambda *_: os._exit(75)):
        books.save_inventory_book(payload, archive_root=Path(root))


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.payload = {"request_id": "book_inventory_test_0001", "isbn": "0385472579", "title": "Test book"}

    def save(self, **changes):
        return books.save_inventory_book({**self.payload, **changes}, archive_root=self.root)

    def test_manual_subject_in_full_form_without_isbn_and_taxonomy_matches_frontend(self):
        from app.book_taxonomy import SUBJECTS
        result=archive.archive_book_entry(title="Manual book",author="Author",summary="Summary",location="Shelf",tags=["fantasy","obalka"],book_subjects_manual=["Matematika"],archive_root=self.root)
        self.assertEqual(result["item"]["book_subjects"],["Matematika"])
        self.assertEqual(result["item"]["book_subjects_origin"],"manual")
        self.assertNotIn("book_classification",result["item"])
        item=archive.find_article(result["item"]["id"],archive_root=self.root)
        self.assertEqual(json.loads(archive.article_metadata_path(item,archive_root=self.root).read_text())["tags"],["obalka"])
        from scripts.cockpit_quality_gate import node_binary
        result=subprocess.run([node_binary(),"-e","process.stdout.write(JSON.stringify(require('./app/frontend/cockpit/book_facets.js').SUBJECTS))"],capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(result.stdout),list(SUBJECTS))

    def test_manual_subject_is_effective_without_changing_catalog_provenance(self):
        c=self.classification();saved=self.save(book_classification=c,book_subjects_manual=["Matematika"])["item"]
        self.assertEqual(saved["book_subjects"],["Matematika"])
        self.assertEqual(saved["book_subjects_origin"],"manual")
        self.assertEqual(saved["book_classification"],c)
        self.assertEqual(self.save(book_classification=c,book_subjects_manual=["Matematika"])["item"]["id"],saved["id"])
        edited=archive.update_article(article_id=saved["id"],title=saved["title"],text="",category="books",archive_root=self.root)["item"]
        self.assertEqual(edited["book_subjects"],["Matematika"])
        changed=archive.update_article(article_id=saved["id"],title=saved["title"],text="",category="books",book_isbn="9788024932460",archive_root=self.root)["item"]
        self.assertEqual(changed["book_subjects"],[])
        self.assertNotEqual(changed["book_subjects_origin"],"manual")

    def test_manual_subject_on_missing_catalog_and_invalid_subject_never_writes(self):
        for value in [None, "Beletrie", ["román"], ["Beletrie"]*27]:
            with self.assertRaises(ValueError):self.save(book_subjects_manual=value)
        self.assertFalse((self.root/"registry.jsonl").exists())
        saved=self.save(book_subjects_manual=["Beletrie"])["item"]
        self.assertEqual(saved["book_subjects"],["Beletrie"])
        self.assertNotIn("book_classification",saved)
        with self.assertRaises(ValueError):self.save(book_subjects_manual=["Matematika"])

    def classification(self):
        return {"version": 1, "isbn": "9780385472579", "subjects": ["Beletrie"], "genres": ["romány"], "topics": ["historie"], "languages": ["English"], "source_url": "https://www.knihovny.cz/Record/test"}

    def test_catalog_groups_persist_replay_and_old_fingerprint_stays_identical(self):
        from app.book_taxonomy import normalize_classification
        old = self.classification()
        self.assertEqual(normalize_classification(old, old["isbn"]), old)
        self.assertNotIn("groups", normalize_classification(old, old["isbn"]))
        group = {"code": "821.162.3-3", "label": "Česká próza", "subject": "Beletrie"}
        snapshot = {**old, "groups": [group]}
        saved = self.save(book_classification=snapshot)["item"]
        self.assertEqual(saved["book_groups"], [group])
        self.assertEqual(saved["book_groups_origin"], "catalog")
        edited = archive.update_article(article_id=saved["id"], title="Changed", text="", category="books", archive_root=self.root)["item"]
        self.assertEqual(edited["book_groups"], [group])
        self.assertEqual(self.save(book_classification=snapshot)["item"]["title"], "Changed")
        changed = archive.update_article(article_id=saved["id"], title="Changed", text="", category="books", book_isbn="9788024932460", archive_root=self.root)["item"]
        self.assertEqual(changed["book_groups"], [])

    def test_manual_groups_are_separate_and_follow_effective_parent_subject(self):
        snapshot = {**self.classification(), "groups": [{"code": "821.162.3-3", "label": "Česká próza", "subject": "Beletrie"}]}
        saved = self.save(book_classification=snapshot, book_subjects_manual=["Matematika"], book_groups_manual=["51"])["item"]
        self.assertEqual(saved["book_groups"], [{"code": "51", "label": "Matematika", "subject": "Matematika"}])
        self.assertEqual(saved["book_groups_origin"], "manual")
        self.assertEqual(saved["book_classification"], snapshot)
        edited = archive.update_article(article_id=saved["id"], title="Changed", text="", category="books", book_subjects_manual=["Beletrie"], archive_root=self.root)["item"]
        self.assertEqual(edited["book_groups"], [], "Never show a group under a different manual parent")
        cleared = archive.update_article(article_id=saved["id"], title="Changed", text="", category="books", book_groups_manual=[], archive_root=self.root)["item"]
        self.assertEqual(cleared["book_groups_origin"], "manual")
        self.assertEqual(cleared["book_groups"], [], "An explicit empty override does not restore catalog groups")
        changed = archive.update_article(article_id=saved["id"], title="Changed", text="", category="books", book_isbn="9788024932460", archive_root=self.root)["item"]
        self.assertEqual(changed["book_groups_origin"], "")

    def test_invalid_groups_cannot_write_and_manual_group_works_without_isbn(self):
        snapshot = self.classification()
        group = {"code": "821.162.3-3", "label": "Česká próza", "subject": "Beletrie"}
        for bad in [None, {}, [group]*31, [{**group,"subject":"Matematika"}], [{**group,"code":"unknown"}], [{**group,"label":""}], [{**group,"extra":True}]]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.save(book_classification={**snapshot,"groups":bad})
        for codes in [None, "51", ["unknown"], ["51"]]:
            with self.subTest(codes=codes), self.assertRaises(ValueError):
                self.save(book_classification=snapshot, book_groups_manual=codes)
        self.assertFalse((self.root/"registry.jsonl").exists())
        result = archive.archive_book_entry(title="Manual", author="Author", summary="Summary", location="Shelf", book_subjects_manual=["Matematika"], book_groups_manual=["51"], archive_root=self.root)
        self.assertEqual(result["item"]["book_groups"][0]["code"], "51")
        self.assertNotIn("book_classification", result["item"])

    def test_group_payload_resumes_after_crash_without_changing_reserved_metadata(self):
        snapshot = {**self.classification(), "groups": [{"code": "821.162.3-3", "label": "Česká próza", "subject": "Beletrie"}]}
        payload = {**self.payload, "book_classification": snapshot, "book_subjects_manual": ["Matematika"], "book_groups_manual": ["51"]}
        process = multiprocessing.get_context("fork").Process(target=crash_before_registry, args=(str(self.root), payload))
        process.start(); process.join(10)
        self.assertEqual(process.exitcode,75)
        before = json.loads((self.root/"inventory_operations.json").read_text())["operations"][self.payload["request_id"]]
        self.assertEqual(before["metadata"]["book_groups_manual"],["51"])
        with patch.object(books,"fetch_thumbnail",side_effect=AssertionError("Replay must not fetch")):
            saved = books.save_inventory_book(payload, archive_root=self.root)["item"]
            self.assertEqual(books.save_inventory_book(payload, archive_root=self.root)["item"]["id"],saved["id"])
        self.assertEqual(saved["book_groups"][0]["code"],"51")
        self.assertEqual(len(archive.load_article_registry(self.root)),1)

    def test_classification_snapshot_survives_replay_edits_and_isbn_change(self):
        classification = self.classification()
        saved = self.save(book_classification=classification, categories=["vlastní"])["item"]
        self.assertEqual(saved["book_classification"], classification)
        self.assertEqual(saved["tags"], [])
        self.assertEqual(self.save(book_classification=classification, categories=["vlastní"])["item"]["id"], saved["id"])
        edited = archive.update_article(article_id=saved["id"], title="Edited", text="", category="books", tags=saved["tags"], archive_root=self.root)["item"]
        self.assertEqual(edited["book_classification"], classification)
        changed = archive.update_article(article_id=saved["id"], title="Edited", text="", category="books", tags=saved["tags"], book_isbn="9788024932460", archive_root=self.root)["item"]
        self.assertNotIn("book_classification", changed)
        self.assertEqual(changed["tags"], [])
        with self.assertRaises(ValueError):
            self.save(book_classification={**classification, "subjects": ["Matematika"]}, categories=["vlastní"])
        self.assertEqual(len(books.inventory_books(archive_root=self.root)["items"]), 1)

    def test_invalid_classification_never_creates_archive_or_fetches(self):
        classification = self.classification()
        with patch.object(books, "fetch_thumbnail") as fetch:
            for invalid in [None, {}, {**classification, "isbn": "9788024932460"}, {**classification, "subjects": ["Román"]}, {**classification, "source_url": "https://evil.example/Record/a"}, {**classification, "topics": ["a"] * 31}, {**classification, "version": True}]:
                with self.assertRaises(ValueError):
                    self.save(book_classification=invalid, store_cover=True)
            fetch.assert_not_called()
        self.assertFalse((self.root / "registry.jsonl").exists())
        self.assertFalse((self.root / "inventory_operations.json").exists())

    def test_old_pending_fingerprint_and_explicit_enrichment(self):
        # Simulate a pre-upgrade reserved operation, then resume its original payload.
        with patch.object(books, "_finish", side_effect=OSError("interrupted")):
            with self.assertRaises(OSError): self.save()
        document = json.loads((self.root / "inventory_operations.json").read_text())
        old = books.fingerprint({"kind": "create", "isbn": "9780385472579", "title": "Test book", "author": "", "publication_year": "", "additional_copy": False})
        self.assertEqual(document["operations"][self.payload["request_id"]]["fingerprint"], old)
        saved = self.save()["item"]
        self.assertNotIn("book_classification", saved)
        result = archive.update_article(article_id=saved["id"], title=saved["title"], text="", category="books", tags=["fantasy"], book_classification=self.classification(), archive_root=self.root)["item"]
        self.assertEqual(result["book_classification"], self.classification())
        self.assertEqual(self.save()["item"]["book_classification"], self.classification())

    def test_local_cover_categories_survive_replay_and_serve_offline(self):
        from tests.test_book_thumbnail import jpeg
        image = jpeg()
        with patch.object(books, "fetch_thumbnail", return_value=(image, "stored")) as fetch:
            result = self.save(categories=["humoristické příběhy", "Humoristické příběhy"], store_cover=True)
            replay = self.save(categories=["humoristické příběhy", "Humoristické příběhy"], store_cover=True)
        fetch.assert_called_once_with("9780385472579")
        self.assertEqual(result, replay)
        item = result["item"]
        self.assertEqual(item["tags"], [])
        self.assertEqual(item["book_cover_attachment_id"], "catalog-cover")
        local = archive.get_article_attachment(article_id=item["id"], attachment_id="catalog-cover", variant="thumb", archive_root=self.root)
        self.assertEqual(local["path"].read_bytes(), image)
        self.assertEqual(local["path"].stat().st_mode & 0o777, 0o600)
        self.assertNotIn("cover_bytes", books._operations(self.root)["operations"][self.payload["request_id"]])
        self.assertEqual(len(archive.load_article_registry(self.root)), 1)
        archive.update_article(article_id=item["id"], title="Other edition", text="", category="books", book_isbn="9788025229033", archive_root=self.root)
        self.assertNotIn("book_cover_attachment_id", books.inventory_books(archive_root=self.root)["items"][0])
        self.assertTrue(local["path"].is_file(), "changing edition never deletes the old image")

    def test_cover_failure_saves_uncategorized_book_without_attachment(self):
        with patch.object(books, "fetch_thumbnail", return_value=(None, "not_found")):
            item = self.save(categories=[], store_cover=True)["item"]
        self.assertEqual(item["tags"], [])
        self.assertEqual(item["attachment_count"], 0)
        self.assertEqual(item["book_cover_status"], "not_found")

    def test_interrupted_cover_save_resumes_reserved_bytes_without_download(self):
        from tests.test_book_thumbnail import jpeg
        with patch.object(books, "fetch_thumbnail", return_value=(jpeg(), "stored")), patch.object(archive, "update_registry", side_effect=OSError("interrupted")):
            with self.assertRaises(OSError): self.save(categories=[], store_cover=True)
        before = (self.root / "inventory_operations.json").read_bytes()
        self.assertEqual(books.inventory_operation(self.payload["request_id"], archive_root=self.root)["state"], "pending")
        self.assertEqual(before, (self.root / "inventory_operations.json").read_bytes())
        with patch.object(books, "fetch_thumbnail", side_effect=AssertionError("must use reserved bytes")):
            result = self.save(categories=[], store_cover=True)
        self.assertEqual(result["state"], "done")
        self.assertEqual(len(list(self.root.glob("articles/*/book_cover.jpg"))), 1)

    def test_changed_reserved_cover_is_never_overwritten(self):
        from tests.test_book_thumbnail import jpeg
        with patch.object(books, "fetch_thumbnail", return_value=(jpeg(), "stored")), patch.object(archive, "update_registry", side_effect=OSError("interrupted")):
            with self.assertRaises(OSError): self.save(store_cover=True)
        path = next(self.root.glob("articles/*/book_cover.jpg")); path.write_bytes(b"foreign edit")
        with self.assertRaisesRegex(ValueError, "miniaturu"): self.save(store_cover=True)
        self.assertEqual(path.read_bytes(), b"foreign edit")

    def test_legacy_pending_request_preserves_fingerprint_without_fetch(self):
        with patch.object(archive, "update_registry", side_effect=OSError("interrupted")), self.assertRaises(OSError): self.save()
        with patch.object(books, "fetch_thumbnail", side_effect=AssertionError("legacy request")):
            self.assertEqual(self.save()["state"], "done")

    def test_invalid_categories_and_cover_options_never_write_or_fetch(self):
        with patch.object(books, "fetch_thumbnail") as fetch:
            for changes in [{"categories": "román"}, {"categories": [1]}, {"categories": ["a"] * 11}, {"categories": ["x" * 81]}, {"store_cover": "yes"}]:
                with self.subTest(changes=changes), self.assertRaises(ValueError): self.save(**changes)
        fetch.assert_not_called()
        self.assertFalse((self.root / "inventory_operations.json").exists())

    def locations(self, rows, location="Shelf 1", identity="location_inventory_test_001"):
        return books.assign_inventory_locations({"request_id": identity, "items": [{"id": r["id"], "revision": r["revision"]} for r in rows], "location": location}, archive_root=self.root)

    def test_basic_card_roundtrip_search_and_empty_text(self):
        r = self.save(); item = r["item"]
        self.assertEqual(item["book_isbn"], "9780385472579")
        self.assertEqual(item["book_location"], "")
        self.assertEqual(item["book_author"], "")
        self.assertEqual(item["book_record_state"], "basic")
        self.assertEqual(archive.get_article(article_id=item["id"], archive_root=self.root)["text"], "")
        self.assertEqual(archive.search_articles(query="0385472579", archive_root=self.root)["count"], 1)
        self.assertEqual(books.inventory_books(archive_root=self.root)["missing_location_count"], 1)

    def test_quick_location_is_saved_with_each_copy_and_not_reapplied_on_replay(self):
        first = self.save(book_location="půda")["item"]
        second = {"request_id": "book_inventory_test_0002", "book_location": "jídelna"}
        self.assertEqual(self.save(**second)["state"], "duplicate")
        copy = self.save(**second, additional_copy=True)["item"]
        overview = books.inventory_books(archive_root=self.root)
        self.assertEqual(overview["missing_location_count"], 0)
        self.assertEqual({row["id"]: row["book_location"] for row in overview["items"]},
                         {first["id"]: "půda", copy["id"]: "jídelna"})
        self.locations([first], location="obývák")
        self.assertEqual(self.save(book_location="půda")["item"]["book_location"], "obývák")

    def test_quick_custom_location_is_reserved_and_survives_interruption(self):
        archive.add_book_option(kind="location", value="Police A", archive_root=self.root)
        with patch.object(books, "_finish", side_effect=OSError("interrupted")), self.assertRaises(OSError):
            self.save(book_location="Police A")
        with self.assertRaisesRegex(ValueError, "identita"):
            self.save(book_location="jídelna")
        with patch.object(archive, "list_book_options", return_value={"locations": ["půda"]}):
            result = routes.inventory_action({**self.payload, "book_location": "Police A"}, archive_root=self.root)
        self.assertEqual(result["item"]["book_location"], "Police A")
        self.assertEqual(len(archive.load_article_registry(self.root)), 1)

    def test_quick_location_must_be_an_available_option_before_reservation(self):
        with patch.object(books, "fetch_thumbnail") as fetch:
            for value in (None, [], "", "   ", "Unknown", "x" * 81):
                with self.subTest(value=value):
                    result = routes.inventory_action({**self.payload, "book_location": value, "store_cover": True},
                                                     archive_root=self.root)
                    self.assertFalse(result["accepted"])
            fetch.assert_not_called()
        self.assertFalse((self.root / "inventory_operations.json").exists())
        self.assertFalse((self.root / "registry.jsonl").exists())

    def test_replay_returns_same_card_and_changed_payload_rejected(self):
        item = self.save()["item"]
        self.assertEqual(self.save()["item"]["id"], item["id"])
        with self.assertRaises(ValueError): self.save(title="Different intent")
        self.assertEqual(len(archive.load_article_registry(self.root)), 1)

    def test_isbn10_13_duplicate_and_intentional_copy(self):
        self.save()
        duplicate = self.save(request_id="book_inventory_test_0002", isbn="9780385472579")
        self.assertEqual(duplicate["state"], "duplicate")
        self.assertEqual(len(duplicate["existing"]), 1)
        self.save(request_id="book_inventory_test_0002", additional_copy=True)
        self.assertEqual(len(archive.load_article_registry(self.root)), 2)

    def test_concurrent_same_isbn_creates_one_card(self):
        barrier = threading.Barrier(2); results = []
        def run(n):
            barrier.wait()
            results.append(self.save(request_id=f"book_concurrent_test_{n}"))
        threads = [threading.Thread(target=run, args=(n,)) for n in (1, 2)]
        for t in threads: t.start()
        for t in threads: t.join(10)
        self.assertEqual(sorted(r["state"] for r in results), ["done", "duplicate"])
        self.assertEqual(len(archive.load_article_registry(self.root)), 1)

    def test_invalid_input_cannot_create_card(self):
        for value in ("4006381333931", "9780385472570", "", "not-isbn", 123):
            with self.subTest(value=value), self.assertRaises(ValueError): self.save(isbn=value)
        for values in ({"request_id": "bad"}, {"title": ""}, {"additional_copy": "yes"}, {"cover_url": "https://evil.example"}):
            with self.subTest(values=values), self.assertRaises(ValueError): self.save(**values)
        self.assertFalse((self.root / "registry.jsonl").exists())

    def test_crash_before_publish_resumes_reserved_bytes_once(self):
        context = multiprocessing.get_context("fork")
        process = context.Process(target=crash_before_registry, args=(str(self.root), self.payload))
        process.start(); process.join(10)
        self.assertEqual(process.exitcode, 75)
        before = {p.name: p.read_bytes() for p in self.root.glob("*.json")}
        status = books.inventory_operation(self.payload["request_id"], archive_root=self.root)
        self.assertEqual(status["state"], "pending")
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.root.glob("*.json")})
        self.save(); self.save()
        self.assertEqual(len(archive.load_article_registry(self.root)), 1)

    def test_lost_ack_after_registry_is_readable_without_another_save(self):
        write = books.atomic_write_json
        def fail_final(path, value):
            if path.name == "inventory_operations.json" and any(x["state"] == "done" for x in value["operations"].values()):
                raise OSError("disk result unknown")
            return write(path, value)
        with patch.object(books, "atomic_write_json", side_effect=fail_final), self.assertRaises(OSError): self.save()
        r = books.inventory_operation(self.payload["request_id"], archive_root=self.root)
        self.assertEqual(r["state"], "done")
        self.assertEqual(len(archive.load_article_registry(self.root)), 1)

    def test_replay_does_not_overwrite_later_edit_or_resurrect_removed_card(self):
        item = self.save()["item"]
        archive.update_article(article_id=item["id"], title="Changed", text="", category="books", archive_root=self.root)
        self.assertEqual(self.save()["item"]["title"], "Changed")
        archive.remove_from_registry(self.root / "registry.jsonl", item["id"])
        self.assertEqual(self.save()["state"], "unavailable")
        self.assertEqual(books.inventory_operation(self.payload["request_id"], archive_root=self.root)["state"], "unavailable")
        self.assertFalse(archive.load_article_registry(self.root))

    def test_locations_single_bulk_and_idempotent_replay(self):
        self.save(); self.save(request_id="book_inventory_test_0002", additional_copy=True)
        rows = books.inventory_books(archive_root=self.root)["items"]
        result = self.locations(rows)
        self.assertEqual(len(result["updated_ids"]), 2)
        self.assertEqual(books.inventory_books(archive_root=self.root)["missing_location_count"], 0)
        self.assertEqual(self.locations(rows), result)
        with self.assertRaises(ValueError): self.locations(rows, location="Other intent")

    def test_locations_reject_all_before_write_on_stale_revision(self):
        self.save(); self.save(request_id="book_inventory_test_0002", additional_copy=True)
        rows = books.inventory_books(archive_root=self.root)["items"]
        archive.update_article(article_id=rows[1]["id"], title="Changed", text="", category="books", archive_root=self.root)
        with self.assertRaises(ValueError): self.locations(rows)
        self.assertTrue(all(not x.book_location for x in archive.load_article_registry(self.root)))

    def test_partial_location_failure_resumes_without_overwriting_foreign_edit(self):
        self.save(); self.save(request_id="book_inventory_test_0002", additional_copy=True)
        rows = books.inventory_books(archive_root=self.root)["items"]
        write = books.atomic_write_json
        def fail_second(path, value):
            if path.name == "metadata.json" and path.parent.name == rows[1]["id"]: raise OSError("disk")
            return write(path, value)
        with patch.object(books, "atomic_write_json", side_effect=fail_second), self.assertRaises(OSError): self.locations(rows)
        self.assertEqual(books.inventory_books(archive_root=self.root)["missing_location_count"], 1)
        self.locations(rows)
        self.assertEqual(books.inventory_books(archive_root=self.root)["missing_location_count"], 0)
        # A later user change survives another replay of the old batch.
        archive.update_article(article_id=rows[0]["id"], title="Changed", text="", category="books", book_location="New shelf", archive_root=self.root)
        self.locations(rows)
        self.assertEqual(archive.find_article(rows[0]["id"], archive_root=self.root).book_location, "New shelf")

    def test_basic_editor_preserves_missing_fields_and_clears_wrong_cover(self):
        item = self.save()["item"]
        r = archive.update_article(article_id=item["id"], title="Changed", text="", category="books", book_isbn="9788025229033", archive_root=self.root)
        self.assertEqual(r["item"]["book_cover_url"], "")
        self.assertEqual(r["item"]["book_location"], "")
        r = archive.update_article(article_id=item["id"], title="Changed", text="Real summary", category="books", book_author="Author", book_location="Shelf", archive_root=self.root)
        self.assertEqual(r["item"]["book_record_state"], "")
        with self.assertRaises(ValueError): archive.update_article(article_id=item["id"], title="Changed", text="", category="books", archive_root=self.root)

    def test_corrupt_identity_store_is_not_overwritten(self):
        path = self.root / "inventory_operations.json"; path.write_text('{"version":1,"operations":{"old":null}}')
        with self.assertRaises(ValueError): self.save()
        self.assertIn('"old":null', path.read_text())

    def test_corrupt_registry_is_not_silently_rewritten(self):
        path = self.root / "registry.jsonl"; path.write_text('{broken}\n')
        with self.assertRaises(ValueError): self.save()
        self.assertEqual(path.read_text(), '{broken}\n')

    def test_partial_batch_with_foreign_edit_reports_conflict_and_preserves_it(self):
        self.save(); self.save(request_id="book_inventory_test_0002", additional_copy=True)
        rows = books.inventory_books(archive_root=self.root)["items"]
        write = books.atomic_write_json
        def fail_second(path, value):
            if path.name == "metadata.json" and path.parent.name == rows[1]["id"]: raise OSError("disk")
            return write(path, value)
        with patch.object(books, "atomic_write_json", side_effect=fail_second), self.assertRaises(OSError): self.locations(rows)
        archive.update_article(article_id=rows[0]["id"], title="New title", text="", category="books", book_location="New shelf", archive_root=self.root)
        state = books.inventory_operation("location_inventory_test_001", archive_root=self.root)
        self.assertEqual(state["state"], "conflict")
        with self.assertRaises(ValueError): self.locations(rows)
        self.assertEqual(archive.find_article(rows[0]["id"], archive_root=self.root).book_location, "New shelf")
        self.assertEqual(archive.find_article(rows[1]["id"], archive_root=self.root).book_location, "")

    def test_route_input_and_safe_recovery(self):
        r = routes.inventory_action({**self.payload, "title": ""}, archive_root=self.root)
        self.assertFalse(r["ok"])
        self.assertFalse(r["accepted"])
        self.assertEqual(routes.inventory_action(self.payload, archive_root=self.root)["state"], "done")
        self.assertEqual(routes.inventory_status(self.payload["request_id"], archive_root=self.root)["state"], "done")


class CatalogTests(unittest.TestCase):
    def test_online_cover_sources_and_backlink_behavior(self):
        from scripts.cockpit_quality_gate import node_binary
        result = subprocess.run([node_binary(), str(Path(__file__).with_name("book_cover_sources.test.cjs"))], capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_dynamic_facets(self):
        from scripts.cockpit_quality_gate import node_binary
        result = subprocess.run([node_binary(), str(Path(__file__).with_name("book_facets.test.cjs"))], capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_frontend_behavior(self):
        from scripts.cockpit_quality_gate import node_binary
        result = subprocess.run([node_binary(), str(Path(__file__).with_name("book_quick_add.test.cjs"))], capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
    def test_fast_primary_does_not_wait_for_enrichment(self):
        with patch("app.book_isbn_lookup._lookup_book_in_knihovny", return_value={"isbn": "0385472579", "title": "Book"}), patch("app.book_isbn_lookup._lookup_book_in_open_library") as secondary:
            r = lookup_book_preview(isbn="0385472579")
            secondary.assert_not_called()
            self.assertEqual(r["isbn"], "9780385472579")
            self.assertTrue(r["cover_url"].endswith("/9780385472579-S.jpg?default=false"))
            lookup_book_by_isbn(isbn="0385472579")
            secondary.assert_called_once()

    def test_fallback_unchanged_and_invalid_book_prefix_before_network(self):
        with patch("app.book_isbn_lookup._lookup_book_in_knihovny", side_effect=BookIsbnNotFoundError("none")), patch("app.book_isbn_lookup._lookup_book_in_open_library", return_value={"title": "Fallback"}) as fallback:
            self.assertEqual(lookup_book_preview(isbn="0385472579")["title"], "Fallback")
            with self.assertRaises(ValueError): lookup_book_preview(isbn="4006381333931")
            fallback.assert_called_once()

    def test_cache_canonical_alias_expiry_and_bound(self):
        lookup = Mock(return_value={"isbn": "9780385472579", "title": "Book"}); at = [0]
        cache = books.CatalogPreview(lookup=lookup, clock=lambda: at[0])
        self.assertFalse(cache.preview("0385472579")["cached"])
        self.assertTrue(cache.preview("9780385472579")["cached"])
        self.assertEqual(lookup.call_count, 1)
        at[0] = 86401; cache.preview("0385472579")
        self.assertEqual(lookup.call_count, 2)

    def test_unavailable_catalog_allows_manual_title(self):
        fake = Mock(); fake.preview.side_effect = BookIsbnNotFoundError("none")
        r = routes.inventory_lookup("0385472579", catalog=fake)
        self.assertTrue(r["ok"]); self.assertFalse(r["found"])
        self.assertEqual(r["book"]["title"], "")
        self.assertTrue(r["book"]["cover_url"].startswith("https://covers.openlibrary.org/"))

    def test_http_routes_reject_unknown_query_and_asset_paths(self):
        h = Mock()
        for path in ("/api/library/book/quick-status?request_id=a&request_id=b", "/api/library/books/inventory?extra=1", "/assets/book-scanner/3.1.6/../secret", "/assets/book-scanner/3.1.6/reader.js?x=1"):
            self.assertTrue(routes.book_inventory_get_route(urlparse(path), h))
            self.assertFalse(h.respond_json.call_args.args[0]["ok"])
        self.assertFalse(routes.book_inventory_get_route(urlparse("/api/other"), h))
        self.assertTrue(routes.book_inventory_get_route(urlparse("/assets/book-scanner/3.1.6/zxing_reader.wasm"), h))
        self.assertEqual(h.respond_local_file_bytes.call_args.kwargs["content_type"], "application/wasm")


if __name__ == "__main__": unittest.main()
