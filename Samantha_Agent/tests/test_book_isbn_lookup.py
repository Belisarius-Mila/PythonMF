from __future__ import annotations

import json
import socket
import ssl
import urllib.error
import urllib.parse
import unittest
from unittest.mock import patch

from app.book_isbn_lookup import (
    MAX_BOOK_ISBN_LOOKUP_BYTES,
    BookIsbnCertificateError,
    BookIsbnConnectionRefusedError,
    BookIsbnDnsError,
    BookIsbnHttpError,
    BookIsbnLookupError,
    BookIsbnNotFoundError,
    BookIsbnTlsError,
    BookIsbnTimeoutError,
    create_book_isbn_tls_context,
    isbn10_to_isbn13,
    lookup_book_by_isbn,
    search_public_books,
)


class FakeResponse:
    def __init__(self, body: bytes) -> None:
        self.body = body

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, *_args: object) -> None:
        return None

    def read(self, limit: int) -> bytes:
        return self.body[:limit]


class BookIsbnLookupTests(unittest.TestCase):
    def test_librarian_author_field_and_genre_headings(self):
        def opener(request, **_kwargs):
            self.assertIn("type=Author", request.full_url)
            record = {"id": "test.book", "title": "Stopa", "formats": ["0/BOOKS/"],
                      "subjectsExtended": [{"type": "genre/form", "heading": ["detektivní romány"]}]}
            return FakeResponse(json.dumps({"status": "OK", "records": [record]}).encode())
        match = search_public_books("Příklad", opener=opener, author_only=True)[0]
        self.assertEqual(match["genres"], ["detektivní romány"])
        self.assertIn("detektivní romány", match["subjects"])

    def test_public_topic_search_filters_media_and_returns_original_sources(self):
        def opener(request, **_kwargs):
            self.assertIn('lookfor=historie', request.full_url)
            payload = {"status": "OK", "records": [
                {"id": "example.audio", "title": "Zvukový záznam", "formats": ["0/AUDIO/"]},
                {"id": "example.book", "title": "Historie", "formats": ["0/BOOKS/"],
                 "isbns": ["978-80-7422-105-7"], "summary": ["Obsah z katalogu"],
                 "authors": {"primary": {"Příklad Autor, 1931-2016": []}}},
            ]}
            return FakeResponse(json.dumps(payload).encode())
        results = search_public_books('historie', opener=opener)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['author'], 'Příklad Autor')
        self.assertEqual(results[0]['description'], 'Obsah z katalogu')
        self.assertEqual(results[0]['url'], 'https://www.knihovny.cz/Record/example.book')

    def test_public_topic_search_uses_fallback_when_first_catalog_is_offline(self):
        calls = []
        def opener(request, **_kwargs):
            calls.append(urllib.parse.urlsplit(request.full_url).hostname)
            if len(calls) == 1:
                raise TimeoutError('synthetic timeout')
            return FakeResponse(b'{"docs":[{"title":"A Book","key":"/works/OL12W","author_name":["Writer"]}]}')
        results = search_public_books('history', opener=opener)
        self.assertEqual(calls, ['www.knihovny.cz', 'openlibrary.org'])
        self.assertEqual(results[0]['url'], 'https://openlibrary.org/works/OL12W')

    def test_conspectus_groups_stay_bound_to_their_marc_field(self):
        from app.book_taxonomy import record_classification
        def field(code, name, number="", scheme="Konspekt"):
            return f'<datafield tag="072"><subfield code="a">{code}</subfield><subfield code="x">{name}</subfield><subfield code="9">{number}</subfield><subfield code="2">{scheme}</subfield></datafield>'
        def classify(xml):
            return record_classification({"fullRecord": xml}, isbn="9788024932460", source_url="https://www.knihovny.cz/Record/test")
        fiction = {"code": "821.162.3-3", "label": "Česká próza", "subject": "Beletrie"}
        children = {"code": "821-93", "label": "Literatura pro děti a mládež (beletrie)", "subject": "Literatura pro děti a mládež"}
        xml = '<record>'+field(fiction["code"], fiction["label"])+field(children["code"], children["label"], "26")+'</record>'
        self.assertEqual(classify(xml)["groups"], [fiction, children])
        for invalid in [field("unknown", "Česká próza", "25"), field(fiction["code"], "", "25"),
                        field(fiction["code"], "Česká próza", "13"), field(fiction["code"], "Česká próza", "25", "other"),
                        field(fiction["code"], "Česká próza", "25").replace('</datafield>', '<subfield code="x">Jiné</subfield></datafield>')]:
            with self.subTest(invalid=invalid):
                self.assertEqual(classify('<record>'+invalid+'</record>')["groups"], [])
        self.assertEqual(classify('<record>'+field(fiction["code"], fiction["label"])*2+'</record>')["groups"], [fiction])
        # Text from another MARC field may never supply the missing name.
        xml = '<record><datafield tag="072"><subfield code="a">821.162.3-3</subfield><subfield code="2">Konspekt</subfield></datafield><datafield tag="072"><subfield code="x">Česká próza</subfield><subfield code="2">Konspekt</subfield></datafield></record>'
        self.assertEqual(classify(xml)["groups"], [])

    def test_classification_is_bound_to_selected_record_not_search_facets(self):
        xml = '<collection xmlns="http://www.loc.gov/MARC21/slim"><record><datafield tag="072"><subfield code="a">821.162.3-3</subfield><subfield code="2">Konspekt</subfield></datafield></record></collection>'
        response = {"status": "OK", "facets": {"conspectus_facet_mv": [{"translated": "Matematika"}]}, "records": [
            {"id": "test.first", "title": "First edition", "fullRecord": xml, "languages": ["Czech"],
             "subjectsExtended": [{"type": "genre/form", "heading": ["české příběhy"]}, {"type": "topic", "heading": ["muži a ženy", "humor"]}]},
            {"id": "test.second", "title": "Other edition", "fullRecord": xml.replace("821.162.3-3", "51")}]}
        calls = []
        def opener(request, **_kwargs):
            calls.append(request.full_url)
            return FakeResponse(json.dumps(response).encode())
        result = lookup_book_by_isbn(isbn="9788024932460", enrich=False, opener=opener)
        classification = result["book_classification"]
        self.assertEqual(len(calls), 1)
        self.assertEqual(classification["subjects"], ["Beletrie"])
        self.assertEqual(classification["genres"], ["české příběhy"])
        self.assertEqual(classification["topics"], ["muži a ženy — humor"])
        self.assertEqual(classification["languages"], ["Czech"])
        self.assertEqual(classification["source_url"], result["source_url"])

    def test_marc_language_fallback_uses_only_document_language(self):
        from app.book_taxonomy import record_classification
        xml = '<record><datafield tag="041"><subfield code="a">cze</subfield><subfield code="h">eng</subfield></datafield></record>'
        result = record_classification({"languages": [], "fullRecord": xml}, isbn="9788024932460", source_url="https://www.knihovny.cz/Record/test")
        self.assertEqual(result["languages"], ["čeština"])

    def test_conspectus_exact_groups_and_optional_number_without_guessing(self):
        from app.book_taxonomy import record_classification, SUBJECTS
        self.assertEqual(len(SUBJECTS), 26)
        def classify(content):
            return record_classification({"fullRecord": content}, isbn="9788024932460", source_url="https://www.knihovny.cz/Record/test")["subjects"]
        field = '<datafield tag="072"><subfield code="a">821-93</subfield><subfield code="2">Konspekt</subfield></datafield>'
        self.assertEqual(classify('<record>' + field + '</record>'), ["Literatura pro děti a mládež"])
        self.assertEqual(classify('<record>' + field.replace('821-93', 'not-a-group').replace('</datafield>', '<subfield code="9">13</subfield></datafield>') + '</record>'), ["Matematika"])
        for xml in ['<record>' + field.replace('</datafield>', '<subfield code="9">' + '9' * 5000 + '</subfield></datafield>') .replace('821-93', 'unknown') + '</record>', 'broken', '<record>'+field.replace('821-93', '821-93-unknown')+'</record>', '<record>'+field.replace('Konspekt', 'other')+'</record>', '<collection><record>'+field+'</record><record>'+field+'</record></collection>', '<!DOCTYPE record [<!ENTITY a "secret">]><record>'+field+'</record>']:
            self.assertEqual(classify(xml), [])

    def test_only_typed_catalog_genres_are_categories(self):
        subjects = [{"type": "topic", "heading": ["muži a ženy", "humor"]},
                    {"type": "genre/form", "heading": ["české příběhy"]},
                    {"type": "genre/form", "heading": ["humoristické příběhy"]},
                    {"type": "genre/form", "heading": ["Humoristické příběhy"]},
                    {"type": "genre/form", "heading": "malformed"}, None]
        response = {"status": "OK", "records": [{"id":"test.genres", "title": "Test", "subjectsExtended": subjects}]}
        result = lookup_book_by_isbn(isbn="9781234567897", enrich=False, opener=lambda *_a, **_k: FakeResponse(json.dumps(response).encode()))
        self.assertEqual(result["book_classification"]["genres"], ["české příběhy", "humoristické příběhy"])

    def test_absent_genres_are_empty_without_inference(self):
        for subjects in [None, {}, [], [{"type": "topic", "heading": ["román"]}]]:
            response = {"status": "OK", "records": [{"id":"test.genres", "title": "Román", "subjectsExtended": subjects}]}
            result = lookup_book_by_isbn(isbn="9781234567897", enrich=False, opener=lambda *_a, **_k: FakeResponse(json.dumps(response).encode()))
            self.assertEqual(result["book_classification"]["genres"], [])

    def test_knihovny_is_primary_and_open_library_only_enriches_details(self) -> None:
        knihovny_payload = {
            "status": "OK",
            "resultCount": 1,
            "records": [
                {
                    "id": "synthetic.record-1",
                    "title": "Syntetická česká kniha",
                    "authors": {
                        "primary": {"Testovací autor, 1970-": []},
                        "secondary": {},
                        "corporate": [],
                    },
                }
            ],
        }
        open_library_payload = {
            "ISBN:9781234567897": {
                "title": "Odlišný katalogový název",
                "authors": [{"name": "Odlišný katalogový autor"}],
                "publishers": [{"name": "Testovací nakladatelství"}],
                "publish_date": "Vydání 2026",
                "number_of_pages": 123,
            }
        }
        calls: list[tuple[object, float, object]] = []

        def opener(request: object, *, timeout: float, context: object) -> FakeResponse:
            calls.append((request, timeout, context))
            payload = knihovny_payload if "knihovny.cz" in request.full_url else open_library_payload
            return FakeResponse(json.dumps(payload).encode("utf-8"))

        result = lookup_book_by_isbn(isbn="978-1-23456-789-7", opener=opener)

        self.assertEqual(result["isbn"], "9781234567897")
        self.assertEqual(result["matched_isbn"], "9781234567897")
        self.assertEqual(result["title"], "Syntetická česká kniha")
        self.assertEqual(result["author"], "Testovací autor")
        self.assertEqual(result["publisher"], "Testovací nakladatelství")
        self.assertEqual(result["publish_date"], "Vydání 2026")
        self.assertEqual(result["publication_year"], "2026")
        self.assertEqual(result["number_of_pages"], 123)
        self.assertEqual(result["source_name"], "Knihovny.cz")
        self.assertEqual(result["source_url"], "https://www.knihovny.cz/Record/synthetic.record-1")
        self.assertEqual(len(calls), 2)
        request, timeout, context = calls[0]
        parsed = urllib.parse.urlparse(request.full_url)
        self.assertEqual((parsed.scheme, parsed.netloc, parsed.path), ("https", "www.knihovny.cz", "/api/v1/search"))
        self.assertEqual(
            urllib.parse.parse_qs(parsed.query),
            {
                "lookfor": ["9781234567897"],
                "type": ["ISN"],
                "limit": ["10"],
                "field[]": ["id", "title", "authors", "publicationDates", "publishers", "subjectsExtended", "fullRecord", "languages"],
            },
        )
        self.assertEqual(timeout, 8.0)
        self.assertIsInstance(context, ssl.SSLContext)

    def test_fast_lookup_requests_and_uses_czech_publication_metadata_without_enrichment(self) -> None:
        calls = []

        def opener(request, **_kwargs):
            calls.append(request.full_url)
            self.assertEqual(urllib.parse.urlparse(request.full_url).netloc, "www.knihovny.cz")
            return FakeResponse(json.dumps({"status": "OK", "records": [{
                "id": "synthetic.edition", "title": "České vydání", "authors": {},
                "publicationDates": ["[2024]"], "publishers": ["Český nakladatel"],
            }]}).encode())

        result = lookup_book_by_isbn(isbn="9781234567897", opener=opener, enrich=False)
        self.assertEqual(result["publication_year"], "2024")
        self.assertEqual(result["publish_date"], "[2024]")
        self.assertEqual(result["publisher"], "Český nakladatel")
        self.assertEqual(len(calls), 1, "fast lookup must not wait for Open Library")
        self.assertIn("publicationDates", urllib.parse.parse_qs(urllib.parse.urlparse(calls[0]).query)["field[]"])

    def test_missing_malformed_and_ambiguous_czech_dates_are_not_guessed(self) -> None:
        for dates, expected in [(None, ""), ({"year": "2024"}, ""), ([], ""),
                                ([2024], ""), (["unknown"], ""), (["2001", "2024"], ""),
                                (["2001–2024"], ""), (["©2024", "2024"], "2024")]:
            def opener(_request, **_kwargs):
                return FakeResponse(json.dumps({"status": "OK", "records": [{
                    "title": "Testovací kniha", "publicationDates": dates,
                }]}).encode())

            with self.subTest(dates=dates):
                result = lookup_book_by_isbn(isbn="9781234567897", opener=opener, enrich=False)
                self.assertEqual(result["publication_year"], expected)

    def test_tls_context_uses_declared_certifi_ca_bundle(self) -> None:
        synthetic_context = object()
        with (
            patch("app.book_isbn_lookup.certifi.where", return_value="/test/certifi-ca.pem") as certifi_where,
            patch("app.book_isbn_lookup.ssl.create_default_context", return_value=synthetic_context) as create_context,
        ):
            context = create_book_isbn_tls_context()

        self.assertIs(context, synthetic_context)
        certifi_where.assert_called_once_with()
        create_context.assert_called_once_with(cafile="/test/certifi-ca.pem")

    def test_isbn10_is_looked_up_together_with_its_isbn13_variant(self) -> None:
        open_library_payload = {
            "ISBN:9781234567897": {
                "title": "Syntetická kniha",
                "authors": [{"name": "Testovací autor"}],
            }
        }
        request_urls: list[str] = []

        def opener(request: object, **_kwargs: object) -> FakeResponse:
            request_urls.append(request.full_url)
            parsed = urllib.parse.urlparse(request.full_url)
            if parsed.netloc == "www.knihovny.cz":
                lookfor = urllib.parse.parse_qs(parsed.query)["lookfor"][0]
                records = []
                if lookfor == "9781234567897":
                    records = [{"id": "synthetic.record-13", "title": "Syntetická kniha", "authors": {}}]
                return FakeResponse(json.dumps({"status": "OK", "resultCount": len(records), "records": records}).encode("utf-8"))
            return FakeResponse(json.dumps(open_library_payload).encode("utf-8"))

        result = lookup_book_by_isbn(isbn="123456789X", opener=opener)

        self.assertEqual(isbn10_to_isbn13("123456789X"), "9781234567897")
        self.assertEqual(result["isbn"], "123456789X")
        self.assertEqual(result["matched_isbn"], "9781234567897")
        self.assertEqual(result["source_url"], "https://www.knihovny.cz/Record/synthetic.record-13")
        first_query = urllib.parse.parse_qs(urllib.parse.urlparse(request_urls[0]).query)
        second_query = urllib.parse.parse_qs(urllib.parse.urlparse(request_urls[1]).query)
        self.assertEqual(first_query["lookfor"], ["123456789X"])
        self.assertEqual(second_query["lookfor"], ["9781234567897"])

    def test_invalid_isbn_is_rejected_before_network(self) -> None:
        called = False

        def opener(*_args: object, **_kwargs: object) -> FakeResponse:
            nonlocal called
            called = True
            return FakeResponse(b"{}")

        with self.assertRaises(ValueError):
            lookup_book_by_isbn(isbn="123", opener=opener)
        self.assertFalse(called)

    def test_unknown_isbn_has_specific_safe_result(self) -> None:
        responses = iter((b'{"status":"OK","resultCount":0}', b"{}", b'{"docs": []}'))

        with self.assertRaises(BookIsbnNotFoundError):
            lookup_book_by_isbn(
                isbn="9781234567897",
                opener=lambda *_args, **_kwargs: FakeResponse(next(responses)),
            )

    def test_empty_exact_lookup_falls_back_to_search_index(self) -> None:
        search_payload = {
            "docs": [
                {
                    "title": "Syntetická kniha ze search indexu",
                    "author_name": ["Testovací autor"],
                    "publisher": ["Testovací nakladatelství"],
                    "first_publish_year": 2025,
                    "number_of_pages_median": 245,
                    "isbn": ["978-1-23456-789-7"],
                }
            ]
        }
        request_urls: list[str] = []

        def opener(request: object, **_kwargs: object) -> FakeResponse:
            request_urls.append(request.full_url)
            if request.full_url.startswith("https://www.knihovny.cz/api/v1/search?"):
                return FakeResponse(b'{"status":"OK","resultCount":0}')
            if request.full_url.startswith("https://openlibrary.org/api/books?"):
                return FakeResponse(b"{}")
            return FakeResponse(json.dumps(search_payload).encode("utf-8"))

        result = lookup_book_by_isbn(isbn="9781234567897", opener=opener)

        self.assertEqual(result["matched_isbn"], "9781234567897")
        self.assertEqual(result["title"], "Syntetická kniha ze search indexu")
        self.assertEqual(result["author"], "Testovací autor")
        self.assertEqual(result["publisher"], "Testovací nakladatelství")
        self.assertEqual(result["publish_date"], "2025")
        self.assertEqual(result["number_of_pages"], 245)
        self.assertEqual(len(request_urls), 3)
        search_url = urllib.parse.urlparse(request_urls[2])
        self.assertEqual(
            (search_url.scheme, search_url.netloc, search_url.path),
            ("https", "openlibrary.org", "/search.json"),
        )
        self.assertEqual(
            urllib.parse.parse_qs(search_url.query),
            {
                "isbn": ["9781234567897"],
                "fields": [
                    "title,author_name,publisher,first_publish_year,number_of_pages_median,isbn"
                ],
                "limit": ["10"],
            },
        )

    def test_search_index_rejects_record_without_exact_requested_isbn(self) -> None:
        search_payload = {
            "docs": [
                {
                    "title": "Jiná syntetická kniha",
                    "author_name": ["Jiný autor"],
                    "isbn": ["neplatná hodnota", "9780306406157"],
                }
            ]
        }

        def opener(request: object, **_kwargs: object) -> FakeResponse:
            if request.full_url.startswith("https://www.knihovny.cz/api/v1/search?"):
                return FakeResponse(b'{"status":"OK","resultCount":0}')
            if request.full_url.startswith("https://openlibrary.org/api/books?"):
                return FakeResponse(b"{}")
            return FakeResponse(json.dumps(search_payload).encode("utf-8"))

        with self.assertRaises(BookIsbnNotFoundError):
            lookup_book_by_isbn(isbn="9781234567897", opener=opener)

    def test_isbn10_search_fallback_also_tries_isbn13_variant(self) -> None:
        isbn13 = "9781234567897"
        responses = iter(
            (
                b'{"status":"OK","resultCount":0}',
                b'{"status":"OK","resultCount":0}',
                b"{}",
                b'{"docs": []}',
                json.dumps(
                    {
                        "docs": [
                            {
                                "title": "Syntetická kniha podle ISBN-13",
                                "author_name": ["Testovací autor"],
                                "isbn": [isbn13],
                            }
                        ]
                    }
                ).encode("utf-8"),
            )
        )
        request_urls: list[str] = []

        def opener(request: object, **_kwargs: object) -> FakeResponse:
            request_urls.append(request.full_url)
            return FakeResponse(next(responses))

        result = lookup_book_by_isbn(isbn="123456789X", opener=opener)

        self.assertEqual(result["matched_isbn"], isbn13)
        self.assertEqual(len(request_urls), 5)
        first_search = urllib.parse.parse_qs(urllib.parse.urlparse(request_urls[3]).query)
        second_search = urllib.parse.parse_qs(urllib.parse.urlparse(request_urls[4]).query)
        self.assertEqual(first_search["isbn"], ["123456789X"])
        self.assertEqual(second_search["isbn"], [isbn13])

    def test_search_index_requires_docs_list(self) -> None:
        responses = iter((b'{"status":"OK","resultCount":0}', b"{}", b"{}"))

        with self.assertRaises(BookIsbnLookupError):
            lookup_book_by_isbn(
                isbn="9781234567897",
                opener=lambda *_args, **_kwargs: FakeResponse(next(responses)),
            )

    def test_malformed_and_oversized_responses_are_rejected(self) -> None:
        with self.assertRaises(BookIsbnLookupError):
            lookup_book_by_isbn(
                isbn="9781234567897",
                opener=lambda *_args, **_kwargs: FakeResponse(b"not-json"),
            )
        with self.assertRaises(BookIsbnLookupError):
            lookup_book_by_isbn(
                isbn="9781234567897",
                opener=lambda *_args, **_kwargs: FakeResponse(b"x" * (MAX_BOOK_ISBN_LOOKUP_BYTES + 1)),
            )

    def test_transport_errors_are_distinguished_and_redacted(self) -> None:
        cases = (
            (urllib.error.URLError(TimeoutError("private timeout detail")), BookIsbnTimeoutError),
            (urllib.error.URLError(socket.gaierror("private DNS detail")), BookIsbnDnsError),
            (
                urllib.error.URLError(ssl.SSLCertVerificationError("private certificate detail")),
                BookIsbnCertificateError,
            ),
            (urllib.error.URLError(ssl.SSLError("private TLS detail")), BookIsbnTlsError),
            (urllib.error.URLError(ConnectionRefusedError("private refusal detail")), BookIsbnConnectionRefusedError),
            (urllib.error.URLError("private connection detail"), BookIsbnLookupError),
        )
        for transport_error, expected_type in cases:
            with self.subTest(expected_type=expected_type.__name__):
                def opener(*_args: object, **_kwargs: object) -> FakeResponse:
                    raise transport_error

                with self.assertRaises(expected_type) as raised:
                    lookup_book_by_isbn(isbn="9781234567897", opener=opener)
                self.assertNotIn("private", str(raised.exception))

    def test_http_error_exposes_only_safe_numeric_status(self) -> None:
        def opener(*_args: object, **_kwargs: object) -> FakeResponse:
            raise urllib.error.HTTPError(
                "https://openlibrary.org/private-detail",
                429,
                "private reason",
                {},
                None,
            )

        with self.assertRaises(BookIsbnHttpError) as raised:
            lookup_book_by_isbn(isbn="9781234567897", opener=opener)
        self.assertEqual(raised.exception.status_code, 429)
        self.assertIn("HTTP 429", str(raised.exception))
        self.assertNotIn("private", str(raised.exception))


if __name__ == "__main__":
    unittest.main()
