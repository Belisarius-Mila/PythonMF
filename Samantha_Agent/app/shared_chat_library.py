"""Catalogue and paged reading for Knihovník.

The server owns the archive root. Neither the model nor a browser supplies paths.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import threading
import unicodedata
from urllib.parse import urlsplit

from app.article_archive import (
    CATEGORY_LABELS, DEFAULT_ARCHIVE_ROOT, _serialized_archive_write, archive_text_entry,
    article_item_from_raw, normalize_manual_text, resolve_archive_relative_file,
)
from app.book_inventory import canonical_isbn, cover_url

ITEM_ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,180}')
PAGE_CHARS = 20000
ARTICLE_CATEGORIES = frozenset(CATEGORY_LABELS) - {"books", "recipes", "travel_places"}
ARTICLE_REQUEST = re.compile(r'\b(?:clank\w*|clanek|studi(?:e|i|ich))\b')
NO_ARTICLES = re.compile(
    r'\b(?:bez|zadn\w*|nechci|vynech\w*|nezobraz\w*)\s+(?:(?:odborn\w*|vedeck\w*|dalsi)\s+)?'
    r'(?:clan\w*|studi\w*)\b|\b(?:clan\w*|studi\w*)\s+(?:me\s+)?nezajim\w*')


def fold(text):
    return ''.join(c for c in unicodedata.normalize('NFKD', str(text).casefold()) if not unicodedata.combining(c))


def _title_key(value):
    main_title = re.split(r"\s+[:/]\s*", value or "", maxsplit=1)[0]
    return " ".join(re.findall(r"[a-z0-9]+", fold(main_title)))


def _author_key(value):
    return frozenset(re.findall(r"[a-z]+", fold(value or "")))


def _isbn_keys(values):
    valid = set()
    for value in values:
        try:
            valid.add(canonical_isbn(value))
        except ValueError:
            continue
    return valid


def _group_public_books(web_books, home_books, catalog_available):
    by_isbn, by_title = {}, {}
    for book in home_books:
        for isbn in _isbn_keys([book.get("book_isbn", "")]):
            by_isbn.setdefault(isbn, book)
        by_title.setdefault(_title_key(book["title"]), []).append(book)
    results = {}
    for book in web_books:
        title_key, authors = _title_key(book["title"]), _author_key(book["author"])
        key = (title_key, authors)
        if not title_key:
            continue
        matches = by_title.get(title_key, [])
        isbns = _isbn_keys(book["isbns"])
        owned = next((by_isbn[isbn] for isbn in sorted(isbns) if isbn in by_isbn), None)
        if owned is None and authors:
            owned = next((item for item in matches if authors <= _author_key(item.get("book_author"))), None)
        if key in results and (not owned or results[key]["local_id"]):
            continue
        status = "home" if owned else "check" if matches else "unmatched" if catalog_available else "unknown"
        results[key] = {k: book[k] for k in ("title", "author", "year", "description", "source", "url")}
        isbn = next(iter(sorted(isbns)), "")
        results[key].update(catalog_status=status, local_id=owned["id"] if owned else "",
                            book_location=owned.get("book_location", "") if owned else "",
                            cover_url=cover_url(isbn) if isbn else "")
        if owned:
            results[key]["description"] = owned.get("preview") or results[key]["description"]
            results[key]["image"] = owned.get("image")
    return list(results.values())[:8]

def safe_url(value):
    try:
        if not isinstance(value, str) or len(value) > 2000:
            return ''
        parsed = urlsplit(value)
        return value if parsed.scheme in ('http', 'https') and parsed.hostname and not parsed.username and not parsed.password and not any(ord(c) < 32 for c in value) else ''
    except ValueError:
        return ''


class LibraryReader:
    def __init__(self, archive_root=DEFAULT_ARCHIVE_ROOT):
        self.root = Path(archive_root)
        self.lock = threading.RLock()
        self.signature = None
        self.records = []

    def _records(self):
        registry = self.root / 'registry.jsonl'
        if not registry.exists():
            if self.root.exists() and not self.root.is_dir():
                raise ValueError('Knihovnu nelze načíst.')
            return []
        if registry.is_symlink() or registry.stat().st_size > 16000000:
            raise ValueError('Katalog knihovny nelze ověřit.')
        raw = registry.read_text(encoding='utf-8')
        entries = [json.loads(line) for line in raw.splitlines() if line.strip()]
        if any(not isinstance(entry, dict) for entry in entries):
            raise ValueError('Katalog knihovny nelze ověřit.')
        paths = []
        ids = set()
        for entry in entries:
            item = article_item_from_raw(entry)
            if not ITEM_ID.fullmatch(item.id) or item.id in ids:
                raise ValueError('Identitu položek knihovny nelze ověřit.')
            ids.add(item.id)
            path = resolve_archive_relative_file(self.root, item.text_file)
            if path is None:
                # A missing file is honest unavailable content; an escaping path is rejected.
                relative = Path(item.text_file)
                if relative.is_absolute() or '..' in relative.parts or not item.text_file:
                    raise ValueError('Soubor položky není v knihovně.')
                candidate = (self.root / relative).resolve()
                if not candidate.is_relative_to(self.root.resolve()):
                    raise ValueError('Soubor položky není v knihovně.')
            elif not path.is_file() or path.stat().st_size > 4000000:
                raise ValueError('Text položky nelze načíst.')
            paths.append((item, path))
        signature = (hashlib.sha256(raw.encode()).hexdigest(), tuple(
            (item.id, str(path), path.stat().st_mtime_ns, path.stat().st_size) if path else (item.id, '')
            for item, path in paths))
        if signature == self.signature:
            return self.records
        records = []
        size = 0
        for item, path in paths:
            text = path.read_text(encoding='utf-8').strip() if path else ''
            size += len(text)
            if size > 64000000:
                raise ValueError('Knihovna překračuje kapacitu tohoto čtecího pilotu.')
            summary = item.to_summary()
            record = {k: summary.get(k, '') for k in ('id', 'title', 'category', 'category_label', 'book_author', 'book_location', 'book_publication_year', 'book_isbn')}
            record.update(source_url=safe_url(item.canonical_url or item.source_url),
                          text_available=path is not None, text_chars=len(text),
                          content_kind='Uložená anotace / poznámky ke knize' if item.category == 'books' else 'Uložený text',
                          preview=text[:700 if item.category == 'books' else 300], image=None)
            if item.category == 'books':
                classification = summary.get('book_classification') or {}
                record.update({field: classification.get(field, []) for field in ('genres', 'languages', 'topics')})
                record['subjects'] = summary.get('book_subjects', [])
                record['book_tags'] = list(item.tags)
                record['group_names'] = [g.get('label', '') for g in summary.get('book_groups', [])]
                isbns = _isbn_keys([item.book_isbn])
                record['cover_url'] = item.book_cover_url or (cover_url(next(iter(isbns))) if isbns else '')
            if item.category == 'travel_places':
                record.update(visit_state=item.visit_state, visit_state_label=summary['visit_state_label'])
            image = next((a for a in item.attachments
                          if (item.category != 'books' or a.id == summary.get('book_cover_attachment_id'))
                          and a.mime_type.startswith('image/') and (a.thumb_file or a.readable_file or a.original_file)), None)
            if image:
                record['image'] = {'attachment_id': image.id, 'variant': 'thumb' if image.thumb_file else 'readable' if image.readable_file else 'original'}
            records.append((record, text))
        self.signature, self.records = signature, records
        return records

    def detail(self, item_id, offset=0, digest=''):
        if not isinstance(item_id, str) or not ITEM_ID.fullmatch(item_id) or type(offset) is not int or offset < 0:
            raise ValueError('Neplatná položka nebo část textu.')
        with self.lock:
            record = next((r for r in self._records() if r[0]['id'] == item_id), None)
            if record is None:
                raise ValueError('Položka už v knihovně není.')
            item, text = record
            sha = hashlib.sha256(text.encode()).hexdigest()
            if (offset and not digest) or (digest and digest != sha) or offset > len(text):
                raise ValueError('Text se změnil. Otevři položku znovu od začátku.')
            end = min(len(text), offset + PAGE_CHARS)
            return {'ok': True, 'item': dict(item), 'text': text[offset:end], 'offset': offset,
                    'next_offset': end, 'more': end < len(text), 'total_chars': len(text), 'sha256': sha}


@_serialized_archive_write
def save_recipe(reader, recipe, *, archive_root):
    """Deduplicate under the same archive lock as manual entries, then check the actual stored text."""
    title, text = recipe['title'], recipe['text']
    for item, stored in reader._records():
        if (item['category'] == 'recipes' and item['title'].casefold() == title.casefold()
                and normalize_manual_text(stored) == text):
            return {'saved_id': item['id'], 'duplicate': True}
    result = archive_text_entry(title=title, text=text, category='recipes',
                                source_label='Knihovník', archive_root=archive_root)
    saved_id = result['item']['id']
    reader.signature = None
    if not any(item['id'] == saved_id and item['category'] == 'recipes'
               and item['title'] == title and stored == text for item, stored in reader._records()):
        raise ValueError('Recept se nepodařilo ověřit v knihovně.')
    return {'saved_id': saved_id, 'duplicate': False}


READER = LibraryReader()
