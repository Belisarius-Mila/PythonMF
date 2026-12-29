"""Private, replaceable additions. Neither the registry nor a book is edited."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import threading
import time

from app.book_inventory import canonical_isbn
from app.book_isbn_lookup import BookIsbnLookupError, search_public_books
from app.book_thumbnail import fetch_thumbnail
from app.file_persistence import atomic_create_bytes, atomic_write_json

AI_FIELDS = ('summary', 'genre', 'aliases', 'series', 'author_note')
_LOCK = threading.Lock()
_JOBS = {}


def progress(root):
    with _LOCK:
        return dict(_JOBS.get(Path(root), {}))


def _path(root, item):
    folder = Path(root) / '.librarian'
    if folder.is_symlink():
        raise ValueError('Neplatná složka doplňků.')
    key = [item.get(k, '') for k in ('id', 'book_isbn', 'title', 'book_author')]
    return folder / (hashlib.sha256(json.dumps(key).encode()).hexdigest() + '.json')


def read(root, item):
    path = _path(root, item)
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 32000:
            return {}
        data = json.loads(path.read_text(encoding='utf-8'))
        return data if isinstance(data, dict) and data.get('version') == 1 else {}
    except (OSError, ValueError):
        return {}


def decorate(root, book):
    result = dict(book)
    try:
        data = read(root, book)
        if data.get('cover') and _path(root, book).with_suffix('.jpg').is_file():
            result['cached_cover'] = True
        if data.get('catalog'):
            result['catalog_extra'] = data['catalog']
        if data.get('ai'):
            result['ai_extra'] = data['ai']
    except (ValueError, OSError):
        pass
    return result


def cover(root, book):
    file = _path(root, book).with_suffix('.jpg')
    if not file.is_symlink() and file.is_file() and file.stat().st_size <= 65536:
        return file.read_bytes()
    return None


def remember(root, item, extra):
    """Only store book facts. Never store the question, answer or location."""
    facts = {key: extra[key].strip()[:900] for key in AI_FIELDS
             if isinstance(extra.get(key), str) and extra[key].strip()}
    if not facts:
        return
    with _LOCK:
        current = read(root, item)
        current['ai'] = {**current.get('ai', {}), **facts}
        atomic_write_json(_path(root, item), {**current, 'version': 1})


def _enrich(root, item, isbn):
    # Only an exact edition can supply an annotation for this copy.
    catalog = {}
    try:
        for record in search_public_books(isbn):
            matches = False
            for key in record['isbns']:
                try:
                    matches |= canonical_isbn(key) == isbn
                except ValueError:
                    continue
            if matches:
                catalog = {key: record.get(key, '') for key in ('description', 'subjects', 'source', 'url')}
                catalog['genres'] = record.get('genres', [])
                break
    except (BookIsbnLookupError, ValueError, OSError):
        pass
    path = _path(root, item)
    image = path.with_suffix('.jpg')
    if not item.get('image') and not image.exists():
        content, status = fetch_thumbnail(isbn)
        if content and status == 'stored':
            atomic_create_bytes(image, content)
    with _LOCK:
        current = read(root, item)
        if catalog:
            current['catalog'] = catalog
        atomic_write_json(path, {**current, 'version': 1, 'checked': time.time(),
                                 'cover': image.is_file() and not image.is_symlink()})
        return bool(catalog or image.is_file())


def schedule(root, books, *, inventory=False):
    """Deduplicate overlapping requests and resume a batch from checked ISBNs."""
    root = Path(root)
    candidates = []
    for book in books:
        try:
            candidates.append((book, canonical_isbn(book.get('book_isbn', ''))))
        except ValueError:
            continue
    if not candidates and not inventory:
        return
    with _LOCK:
        if _JOBS.get(root, {}).get('running'):
            return
        job = {'running': True, 'inventory': inventory, 'total': len(candidates),
               'done': 0, 'found': 0, 'cached': 0}
        _JOBS[root] = job

    def run():
        try:
            for book, isbn in candidates:
                try:
                    data = read(root, book)
                    if time.time() - data.get('checked', 0) < (2592000 if data.get('catalog') else 86400):
                        with _LOCK:
                            job['cached'] += 1
                        continue
                    if _enrich(root, book, isbn):
                        with _LOCK:
                            job['found'] += 1
                    time.sleep(.3)
                except (ValueError, OSError, RuntimeError, TypeError):
                    continue
                finally:
                    with _LOCK:
                        job['done'] += 1
        finally:
            with _LOCK:
                job['running'] = False

    threading.Thread(target=run, daemon=True, name='library-catalog').start()
