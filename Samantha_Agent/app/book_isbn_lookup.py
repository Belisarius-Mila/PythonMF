from __future__ import annotations

import errno
import json
import re
import socket
import ssl
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable

import certifi

from app.article_archive import normalize_book_isbn
from app.book_taxonomy import record_classification


OPEN_LIBRARY_BOOKS_API = "https://openlibrary.org/api/books"
OPEN_LIBRARY_SEARCH_API = "https://openlibrary.org/search.json"
OPEN_LIBRARY_SOURCE_NAME = "Open Library"
KNIHOVNY_SEARCH_API = "https://www.knihovny.cz/api/v1/search"
KNIHOVNY_SOURCE_NAME = "Knihovny.cz"
MAX_BOOK_ISBN_LOOKUP_BYTES = 512 * 1024
DEFAULT_BOOK_ISBN_LOOKUP_TIMEOUT = 8.0


class BookIsbnLookupError(RuntimeError):
    """Raised when the fixed external catalog cannot be queried safely."""


class BookIsbnNotFoundError(BookIsbnLookupError):
    """Raised when the fixed external catalog has no record for the ISBN."""


class BookIsbnTimeoutError(BookIsbnLookupError):
    """Raised when the fixed external catalog does not answer in time."""


class BookIsbnConnectionRefusedError(BookIsbnLookupError):
    """Raised when the fixed external catalog refuses the connection."""


class BookIsbnConnectionError(BookIsbnLookupError):
    """Raised when the fixed external catalog cannot be reached."""


class BookIsbnDnsError(BookIsbnConnectionError):
    """Raised when the fixed external catalog hostname cannot be resolved."""


class BookIsbnCertificateError(BookIsbnConnectionError):
    """Raised when the fixed external catalog certificate cannot be verified."""


class BookIsbnTlsError(BookIsbnConnectionError):
    """Raised when a secure connection to the fixed external catalog fails."""


class BookIsbnHttpError(BookIsbnLookupError):
    """Raised when the fixed external catalog responds with an HTTP error."""

    def __init__(self, status_code: int) -> None:
        self.status_code = status_code if 100 <= status_code <= 599 else 0
        status_label = str(self.status_code) if self.status_code else "chybu"
        super().__init__(f"Veřejný katalog vrátil HTTP {status_label}. Zkus to později.")


def lookup_book_by_isbn(
    *,
    isbn: str,
    opener: Callable[..., Any] | None = None,
    timeout: float = DEFAULT_BOOK_ISBN_LOOKUP_TIMEOUT,
    tls_context: ssl.SSLContext | None = None,
    enrich: bool = True,
) -> dict[str, Any]:
    normalized_isbn = normalize_book_isbn(isbn)
    if not normalized_isbn:
        raise ValueError("Vyplň ISBN knihy.")

    isbn_candidates = [normalized_isbn]
    if len(normalized_isbn) == 10:
        isbn_candidates.append(isbn10_to_isbn13(normalized_isbn))

    open_request = opener or urllib.request.urlopen
    verified_tls_context = tls_context or create_book_isbn_tls_context()
    primary_error: BookIsbnLookupError | None = None
    try:
        result = _lookup_book_in_knihovny(
            normalized_isbn,
            isbn_candidates,
            opener=open_request,
            timeout=timeout,
            tls_context=verified_tls_context,
        )
    except BookIsbnLookupError as exc:
        primary_error = exc
    else:
        if not enrich:
            return result
        try:
            open_library = _lookup_book_in_open_library(
                normalized_isbn,
                isbn_candidates,
                opener=open_request,
                timeout=timeout,
                tls_context=verified_tls_context,
            )
        except BookIsbnLookupError:
            open_library = None
        if open_library:
            for field in ("publisher", "publish_date", "publication_year", "number_of_pages"):
                if open_library.get(field):
                    result[field] = open_library[field]
        return result

    try:
        return _lookup_book_in_open_library(
            normalized_isbn,
            isbn_candidates,
            opener=open_request,
            timeout=timeout,
            tls_context=verified_tls_context,
        )
    except BookIsbnLookupError as fallback_error:
        if primary_error is not None and not isinstance(primary_error, BookIsbnNotFoundError):
            raise primary_error
        raise fallback_error


def lookup_book_preview(
    *,
    isbn: str,
    opener: Callable[..., Any] | None = None,
    timeout: float = 3.0,
    tls_context: ssl.SSLContext | None = None,
) -> dict[str, Any]:
    normalized_isbn = normalize_book_isbn(isbn)
    if not normalized_isbn:
        raise ValueError("Vyplň ISBN knihy.")

    canonical_isbn = isbn10_to_isbn13(normalized_isbn) if len(normalized_isbn) == 10 else normalized_isbn
    if not canonical_isbn.startswith(("978", "979")):
        raise ValueError("Náhled vyžaduje ISBN knihy s prefixem 978 nebo 979.")

    result = lookup_book_by_isbn(
        isbn=normalized_isbn,
        opener=opener,
        timeout=timeout,
        tls_context=tls_context,
        enrich=False,
    )
    result["isbn"] = canonical_isbn
    result["cover_url"] = f"https://covers.openlibrary.org/b/isbn/{canonical_isbn}-S.jpg?default=false"
    return result


def _lookup_book_in_knihovny(
    normalized_isbn: str,
    isbn_candidates: list[str],
    *,
    opener: Callable[..., Any],
    timeout: float,
    tls_context: ssl.SSLContext,
) -> dict[str, Any]:
    for candidate in isbn_candidates:
        query = urllib.parse.urlencode(
            {
                "lookfor": candidate,
                "type": "ISN",
                "limit": 10,
                "field[]": ["id", "title", "authors", "publicationDates", "publishers", "subjectsExtended", "fullRecord", "languages"],
            },
            doseq=True,
        )
        payload = _request_json(
            f"{KNIHOVNY_SEARCH_API}?{query}",
            opener=opener,
            timeout=timeout,
            tls_context=tls_context,
            catalog_host="www.knihovny.cz",
        )
        if payload.get("status") != "OK":
            raise BookIsbnLookupError("Český katalog vrátil neplatnou odpověď.")
        records = payload.get("records", [])
        if not isinstance(records, list):
            raise BookIsbnLookupError("Český katalog vrátil neplatnou odpověď.")
        for record in records:
            if not isinstance(record, dict):
                continue
            title = _clean_text(record.get("title"), 500)
            author = _knihovny_author(record.get("authors"))
            if not title and not author:
                continue
            record_id = _clean_text(record.get("id"), 300)
            source_url = ""
            if record_id:
                safe_record_id = urllib.parse.quote(record_id, safe="._-")
                source_url = f"https://www.knihovny.cz/Record/{safe_record_id}"
            dates = record.get("publicationDates")
            dates = [_clean_text(value, 100) for value in dates if isinstance(value, str)] if isinstance(dates, list) else []
            years = {year for value in dates for year in re.findall(r"(?<![0-9])([12][0-9]{3})(?![0-9])", value)}
            return {
                "isbn": normalized_isbn,
                "matched_isbn": candidate,
                "title": title,
                "author": author,
                "publisher": _join_catalog_values(record.get("publishers"), 300),
                "publish_date": "; ".join(dates)[:100],
                "publication_year": next(iter(years)) if len(years) == 1 else "",
                "number_of_pages": 0,
                **({"book_classification": record_classification(record, isbn=normalized_isbn, source_url=source_url)} if source_url else {}),
                "source_name": KNIHOVNY_SOURCE_NAME,
                "source_url": source_url,
            }
    raise BookIsbnNotFoundError("Pro toto ISBN nebyla v českém katalogu nalezena kniha.")


def _lookup_book_in_open_library(
    normalized_isbn: str,
    isbn_candidates: list[str],
    *,
    opener: Callable[..., Any],
    timeout: float,
    tls_context: ssl.SSLContext,
) -> dict[str, Any]:

    query = urllib.parse.urlencode(
        {
            "bibkeys": ",".join(f"ISBN:{candidate}" for candidate in isbn_candidates),
            "jscmd": "data",
            "format": "json",
        }
    )
    payload = _request_json(
        f"{OPEN_LIBRARY_BOOKS_API}?{query}",
        opener=opener,
        timeout=timeout,
        tls_context=tls_context,
        catalog_host="openlibrary.org",
    )

    matched_isbn = ""
    record: dict[str, Any] | None = None
    for candidate in isbn_candidates:
        candidate_record = payload.get(f"ISBN:{candidate}")
        if isinstance(candidate_record, dict):
            matched_isbn = candidate
            record = candidate_record
            break
    if not isinstance(record, dict):
        matched_isbn, record = _lookup_book_in_search_index(
            isbn_candidates,
            opener=opener,
            timeout=timeout,
            tls_context=tls_context,
        )

    title = _clean_text(record.get("title"), 500)
    author = _join_catalog_values(record.get("authors") or record.get("author_name"), 300)
    publisher = _join_catalog_values(record.get("publishers") or record.get("publisher"), 300)
    publish_date = _clean_text(record.get("publish_date") or record.get("first_publish_year"), 100)
    number_of_pages = _safe_page_count(
        record.get("number_of_pages") or record.get("number_of_pages_median")
    )
    if not title and not author:
        raise BookIsbnNotFoundError("Katalog pro toto ISBN nevrátil použitelný název ani autora.")

    return {
        "isbn": normalized_isbn,
        "matched_isbn": matched_isbn,
        "title": title,
        "author": author,
        "publisher": publisher,
        "publish_date": publish_date,
        "publication_year": _extract_publication_year(publish_date),
        "number_of_pages": number_of_pages,
        "source_name": OPEN_LIBRARY_SOURCE_NAME,
        "source_url": f"https://openlibrary.org/isbn/{matched_isbn}",
    }


def _lookup_book_in_search_index(
    isbn_candidates: list[str],
    *,
    opener: Callable[..., Any],
    timeout: float,
    tls_context: ssl.SSLContext,
) -> tuple[str, dict[str, Any]]:
    fields = "title,author_name,publisher,first_publish_year,number_of_pages_median,isbn"
    for candidate in isbn_candidates:
        query = urllib.parse.urlencode(
            {
                "isbn": candidate,
                "fields": fields,
                "limit": 10,
            }
        )
        payload = _request_json(
            f"{OPEN_LIBRARY_SEARCH_API}?{query}",
            opener=opener,
            timeout=timeout,
            tls_context=tls_context,
            catalog_host="openlibrary.org",
        )
        docs = payload.get("docs")
        if not isinstance(docs, list):
            raise BookIsbnLookupError("Veřejný katalog vrátil neplatnou odpověď.")
        for record in docs:
            if not isinstance(record, dict):
                continue
            matched_isbn = _matched_search_isbn(record, isbn_candidates)
            if matched_isbn:
                return matched_isbn, record
    raise BookIsbnNotFoundError("Pro toto ISBN nebyla v katalogu nalezena kniha.")



def search_public_books(query: str, *, opener=None, author_only: bool = False) -> list[dict[str, Any]]:
    """Search public bibliographic records by topic, title or author."""
    query = query.strip()
    if not query or len(query) > 240:
        raise ValueError("Hledaný knižní dotaz musí mít nejvýše 240 znaků.")
    open_request = opener or urllib.request.urlopen
    tls_context = create_book_isbn_tls_context()
    sources_reached = 0
    requests = (
        (KNIHOVNY_SEARCH_API, {"lookfor": query, "type": "Author" if author_only else "AllFields", "limit": 24,
            "field[]": ["id", "title", "authors", "formats", "publicationDates", "isbns", "summary", "subjectsExtended"]},
            "www.knihovny.cz", "records", _knihovny_topic_record, 12),
        (OPEN_LIBRARY_SEARCH_API, {"author" if author_only else "q": query, "fields": "key,title,author_name,isbn,first_publish_year,subject", "limit": 12},
            "openlibrary.org", "docs", _open_library_topic_record, 6),
    )
    for endpoint, params, host, field, parse, timeout in requests:
        url = f"{endpoint}?{urllib.parse.urlencode(params, doseq=True)}"
        try:
            payload = _request_json(url, opener=open_request, timeout=timeout, tls_context=tls_context,
                                    catalog_host=host)
        except BookIsbnLookupError:
            continue
        records = payload.get(field)
        if not isinstance(records, list) or (field == "records" and payload.get("status") != "OK"):
            continue
        sources_reached += 1
        results = [parse(row) for row in records[:24] if isinstance(row, dict)]
        books = [row for row in results if row is not None]
        if books:
            return books
    if not sources_reached:
        raise BookIsbnLookupError("Veřejné knižní katalogy se nepodařilo načíst.")
    return []


def _knihovny_topic_record(record: dict[str, Any]) -> dict[str, Any] | None:
    formats = record.get("formats")
    if not isinstance(formats, list) or not any(isinstance(v, str) and v.startswith("0/BOOKS/") for v in formats):
        return None
    title = _clean_text(record.get("title"), 500)
    record_id = _clean_text(record.get("id"), 300)
    if not title or not record_id:
        return None
    isbns = record.get("isbns")
    headings, genres = [], []
    for field in (record.get("subjectsExtended") or []):
        if not isinstance(field, dict) or not isinstance(field.get("heading"), list):
            continue
        label = " — ".join(_clean_text(part, 120) for part in field["heading"] if isinstance(part, str))
        if label:
            headings.append(label)
            if field.get("type") == "genre/form":
                genres.append(label[:120])
    return {"title": title, "author": _knihovny_author(record.get("authors")),
            "year": _extract_publication_year(_join_catalog_values(record.get("publicationDates"), 100)),
            "description": _join_catalog_values(record.get("summary"), 950),
            "subjects": ", ".join(headings)[:950] or _join_catalog_values(record.get("subjectsExtended"), 950),
            "genres": genres[:12],
            "isbns": isbns[:30] if isinstance(isbns, list) else [],
            "source": KNIHOVNY_SOURCE_NAME,
            "url": f"https://www.knihovny.cz/Record/{urllib.parse.quote(record_id, safe='._-')}"}


def _open_library_topic_record(record: dict[str, Any]) -> dict[str, Any] | None:
    key = record.get("key")
    title = _clean_text(record.get("title"), 500)
    if not title or not isinstance(key, str) or not re.fullmatch(r"/works/OL[0-9]+W", key):
        return None
    isbns = record.get("isbn")
    return {"title": title, "author": _join_catalog_values(record.get("author_name"), 300),
            "year": _extract_publication_year(record.get("first_publish_year")), "description": "",
            "subjects": _join_catalog_values(record.get("subject"), 950),
            "isbns": isbns[:100] if isinstance(isbns, list) else [],
            "source": OPEN_LIBRARY_SOURCE_NAME, "url": f"https://openlibrary.org{key}"}

def _request_json(
    url: str,
    *,
    opener: Callable[..., Any],
    timeout: float,
    tls_context: ssl.SSLContext,
    catalog_host: str,
) -> dict[str, Any]:
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "Samantha-Knihovna/1.0 ISBN lookup",
        },
        method="GET",
    )
    try:
        with opener(request, timeout=timeout, context=tls_context) as response:
            raw = response.read(MAX_BOOK_ISBN_LOOKUP_BYTES + 1)
    except urllib.error.HTTPError as exc:
        raise BookIsbnHttpError(int(exc.code or 0)) from exc
    except (urllib.error.URLError, OSError, TimeoutError) as exc:
        raise _safe_transport_error(exc, catalog_host=catalog_host) from exc

    if len(raw) > MAX_BOOK_ISBN_LOOKUP_BYTES:
        raise BookIsbnLookupError("Odpověď veřejného katalogu byla příliš velká.")
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise BookIsbnLookupError("Veřejný katalog vrátil neplatnou odpověď.") from exc
    if not isinstance(payload, dict):
        raise BookIsbnLookupError("Veřejný katalog vrátil neplatnou odpověď.")
    return payload


def create_book_isbn_tls_context() -> ssl.SSLContext:
    """Build a verified TLS context from the application's declared CA bundle."""

    return ssl.create_default_context(cafile=certifi.where())


def isbn10_to_isbn13(isbn10: str) -> str:
    normalized = normalize_book_isbn(isbn10)
    if len(normalized) != 10:
        raise ValueError("Převod vyžaduje platné ISBN-10.")
    base = f"978{normalized[:9]}"
    checksum = (10 - sum((1 if index % 2 == 0 else 3) * int(char) for index, char in enumerate(base)) % 10) % 10
    return f"{base}{checksum}"


def _safe_transport_error(exc: BaseException, *, catalog_host: str) -> BookIsbnLookupError:
    reason = exc.reason if isinstance(exc, urllib.error.URLError) else exc
    if isinstance(reason, (TimeoutError, socket.timeout)):
        return BookIsbnTimeoutError("Veřejný katalog neodpověděl včas. Zkus to znovu.")
    if isinstance(reason, socket.gaierror):
        return BookIsbnDnsError(f"Název {catalog_host} se nepodařilo přeložit pomocí DNS.")
    if isinstance(reason, ssl.SSLCertVerificationError):
        return BookIsbnCertificateError("Python nedokázal ověřit TLS certifikát veřejného katalogu.")
    if isinstance(reason, ssl.SSLError):
        return BookIsbnTlsError("Python nedokázal navázat zabezpečené TLS spojení s veřejným katalogem.")
    if isinstance(reason, ConnectionRefusedError) or getattr(reason, "errno", None) == errno.ECONNREFUSED:
        return BookIsbnConnectionRefusedError("Veřejný katalog odmítl spojení. Zkus to později.")
    return BookIsbnConnectionError("K veřejnému katalogu se nepodařilo připojit. Zkus to později.")


def _clean_text(value: Any, limit: int) -> str:
    return " ".join(str(value or "").split())[:limit]


def _join_catalog_values(value: Any, limit: int) -> str:
    if not isinstance(value, list):
        return ""
    names: list[str] = []
    for item in value:
        name = _clean_text(item.get("name") if isinstance(item, dict) else item, limit)
        if name:
            names.append(name)
    return ", ".join(names)[:limit]


def _knihovny_author(value: Any) -> str:
    if not isinstance(value, dict):
        return ""
    for group in ("primary", "secondary", "corporate"):
        raw_group = value.get(group)
        candidates = list(raw_group) if isinstance(raw_group, dict) else raw_group
        if not isinstance(candidates, list):
            continue
        names: list[str] = []
        for candidate in candidates:
            raw_name = candidate.get("name") if isinstance(candidate, dict) else candidate
            name = _clean_text(raw_name, 300)
            name = re.sub(r",\s*[0-9]{4}(?:-[0-9]{0,4})?\s*$", "", name).strip(" ,")
            if name and name not in names:
                names.append(name)
        if names:
            return ", ".join(names)[:300]
    return ""


def _extract_publication_year(value: Any) -> str:
    match = re.search(r"(?<![0-9])([12][0-9]{3})(?![0-9])", str(value or ""))
    return match.group(1) if match else ""


def _matched_search_isbn(record: dict[str, Any], isbn_candidates: list[str]) -> str:
    values = record.get("isbn")
    if not isinstance(values, list):
        return ""
    normalized_values: set[str] = set()
    for value in values:
        try:
            normalized_value = normalize_book_isbn(str(value))
        except ValueError:
            continue
        if normalized_value:
            normalized_values.add(normalized_value)
    return next((candidate for candidate in isbn_candidates if candidate in normalized_values), "")


def _safe_page_count(value: Any) -> int:
    try:
        count = int(value)
    except (TypeError, ValueError):
        return 0
    return count if 0 < count <= 100_000 else 0
