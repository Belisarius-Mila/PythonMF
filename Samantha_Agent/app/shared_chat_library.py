"""Read-only library retrieval for the paired operating conversation.

The server owns the archive root. Neither the model nor a browser supplies paths.
Retrieval enriches the original turn; it never starts another model request.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import threading
import unicodedata
from urllib.parse import urlsplit

from app.article_archive import CATEGORY_LABELS, DEFAULT_ARCHIVE_ROOT, article_item_from_raw, resolve_archive_relative_file
from app.book_inventory import canonical_isbn, cover_url
from app.book_isbn_lookup import BookIsbnLookupError, search_public_books

ITEM_ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,180}')
MAX_RESULTS = 12
PAGE_CHARS = 20000
CONTEXT_CHARS = 120000
ARTICLE_CATEGORIES = frozenset(CATEGORY_LABELS) - {"books", "recipes", "travel_places"}
CRIME_FICTION = re.compile(r'\b(?:detektiv(?:k\w*|n\w*)|krimi)\b', re.IGNORECASE)
CRIME_FICTION_MATCH = re.compile(r'\b(?:detektiv\w*|krimi)\b')
ARTICLE_REQUEST = re.compile(r'\b(?:clank\w*|clanek|studi(?:e|i|ich))\b')
NO_ARTICLES = re.compile(
    r'\b(?:bez|zadn\w*|nechci|vynech\w*|nezobraz\w*)\s+(?:(?:odborn\w*|vedeck\w*|dalsi)\s+)?'
    r'(?:clan\w*|studi\w*)\b|\b(?:clan\w*|studi\w*)\s+(?:me\s+)?nezajim\w*')
STOP = set('a aby aj ale ano asi az bez bych bys co do doporuc doporucit hledam hledej i jak jaka jake jakou je jen jeste jeho ji jim kde ke knihu knihy knih knihovne knihovny knihovna ktera ktere ktery ma mam mame me mi moje mu na nase nasi nas neco nebo nejake o od otevri prosim pro recept receptu recepty se si s ten tento toho tu ty u ulozene ulozeno ulozeneho ulozenych v ve vlastni vse vsech z za ze zobraz ukaz prvni druhy druha treti ctvrty paty posledni tom teto'.split())


def fold(text):
    return ''.join(c for c in unicodedata.normalize('NFKD', str(text).casefold()) if not unicodedata.combining(c))


def terms(text):
    return list(dict.fromkeys(w[:5] if len(w) > 5 else w for w in re.findall(r'[a-z0-9]+', fold(text)) if w not in STOP and len(w) > 1))[:20]


def categories(text):
    value = fold(text)
    groups = [('books', r'\b(?:knih(?:a|y|u|ou|ach|ami|am)?|knize|knizni)\b'), ('recipes', r'\brecept\w*'),
              ('travel_places', r'\b(?:mist\w*|cestov\w*|vylet\w*|jedeme|pojedeme)'),
              ('science', r'\b(?:vedeck\w*|studii|studie)')]
    return [category for category, pattern in groups if re.search(pattern, value)]



def _book_topic(question):
    first_sentence = re.split(r"(?<=[!?])\s+|(?<!\b[A-Za-zÀ-ž]\.)(?<=\.)\s+|\n", question.strip(), maxsplit=1)[0].strip(" .?!")
    topic = re.sub(r"^(?:knihovníku[, ]+)?(?:najdi|vyhledej|hledej|hledám|doporuč|ukaž|chci|chtěl bych|chtěla bych)\s+(?:mi\s+)?", "", first_sentence,
                   flags=re.IGNORECASE)
    items = r"(?:knihy|knihu|tituly|články|článek|studie|studii)"
    topic = re.sub(rf"^(?:(?:nějaké|veřejné|odborné|vědecké|uložené|jen|pouze)\s+)*{items}(?:\s+(?:a|i)\s+{items})?\s+",
                   "", topic, flags=re.IGNORECASE)
    topic = re.sub(r"^o\s+", "", topic, flags=re.IGNORECASE).strip(" ,;:")
    if len(topic) > 240 and " " in topic[:240]:
        topic = topic[:240].rsplit(" ", 1)[0]
    return topic[:240] if terms(topic) else ""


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


def save_reference(text, messages):
    """Resolve an explicit save request against its latest confirmed answer."""
    value = fold(text)
    if not re.search(r'\buloz(?:it|te|me)?\b', value) or re.search(r'\bneuloz', value):
        return None
    detected_categories = categories(text)
    if 'recipes' in detected_categories:
        category = 'recipes'
    elif 'travel_places' in detected_categories:
        category = 'travel_places'
    else:
        category = 'other'
    visit = {}
    if category == 'travel_places':
        signals = []
        if re.search(r'\b(?:navstivili jsme|byli jsme)\b', value):
            signals.append('visited')
        if re.search(r'\b(?:chceme|chci)\b.*\b(?:jet|navstivit|podivat)\b', value):
            signals.append('want_to_visit')
        if re.search(r'\btip\b', value):
            signals.append('tip')
        if len(signals) == 1:
            visit['visit_state'] = signals[0]
    direct = [safe_url(match.rstrip('.,;')) for match in re.findall(r'https?://[^\s<>]+', text)]
    urls = [url for url in direct if url]
    previous = None
    if not urls:
        previous = next((entry for entry in reversed(messages) if entry.get('status') == 'completed'
                         and entry.get('delivery_confirmed') and entry.get('answer')), None)
        answer = previous['answer'] if previous else ''
        pattern = r'\[[^\]\n]+\]\((https?://(?:[^\s<>()[\]]|\([^\s()]*\))+)\)|(https?://[^\s<>]+)'
        urls = []
        for match in re.finditer(pattern, answer):
            candidate = (match.group(1) or match.group(2)).rstrip('.,;')
            while candidate.endswith(')') and candidate.count(')') > candidate.count('('):
                candidate = candidate[:-1]
            urls.append(safe_url(candidate))
        urls = list(dict.fromkeys(url for url in urls if url))
        if not urls and previous:
            if re.search(r'\b(?:prvni|druh\w*|treti|ctvrt\w*|pat\w*|posledni|[1-9][0-9]?)\b', value) or len(re.findall(r'(?m)^\s*(?:[-*]|\d+[.)])\s+', answer)) > 1:
                return {'notice': 'Vyber konkrétní text nebo odkaz, potom připrav uložení.'}
            return {'text': previous['answer'], 'title': '', 'category': category, **visit}
    ordinal = re.search(r'\b(prvni|druh[yaou]*|treti|ctvrt[yaou]*|pat[yaou]*|posledni|[1-9][0-9]?)\b', value)
    if ordinal:
        word = ordinal.group(1)
        positions = {'prvni': 0, 'treti': 2, 'posledni': len(urls) - 1}
        if word.isdigit():
            index = int(word) - 1
        elif word.startswith('druh'):
            index = 1
        elif word.startswith('ctvrt'):
            index = 3
        elif word.startswith('pat'):
            index = 4
        else:
            index = positions[word]
        urls = [urls[index]] if 0 <= index < len(urls) else []
    if len(urls) != 1:
        return {'notice': 'Vyber konkrétní odkaz u odpovědi, potom připrav uložení.'}
    return {'url': urls[0], 'category': category, **visit}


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
            group_labels = [' '.join(str(g.get(k, '')) for k in ('code', 'label', 'subject')) for g in summary.get('book_groups', [])]
            metadata = ' '.join([item.title, item.book_author, item.book_location, *item.tags, item.book_isbn,
                                 *record.get('genres', []), *record.get('topics', []), *record.get('languages', []),
                                 *summary.get('book_subjects', []), *group_labels])
            records.append((record, text, fold(metadata), fold(text)))
        self.signature, self.records = signature, records
        return records

    def search(self, query, *, exclude_visited=False, only_books=False, allowed_categories=None,
               crime_fiction=False, match_all=False):
        if not isinstance(query, str) or not query.strip() or len(query) > 2000:
            raise ValueError('Napiš hledanou knihu, článek, recept nebo místo (nejvýše 2000 znaků).')
        wanted = allowed_categories if allowed_categories is not None else ['books'] if only_books else categories(query)
        needles = terms(query)
        # Category words and conversational commands are not content search terms.
        needles = [n for n in needles if n not in ('clane', 'clank', 'mist', 'misto', 'cesto', 'vedec', 'studi', 'kniha')]
        isbn = next(iter(_isbn_keys([query])), '') if re.fullmatch(r'[0-9Xx -]{10,20}', query) else ''
        if crime_fiction:
            needles = [n for n in needles if n not in ('detek', 'krimi')] + ['detektiv', 'krimi']
        with self.lock:
            records = self._records()
            ranked = []
            for record, text, metadata, body in records:
                if exclude_visited and record.get('visit_state') == 'visited':
                    continue
                if wanted and record['category'] not in wanted:
                    continue
                if isbn and isbn not in _isbn_keys([record['book_isbn']]):
                    continue
                if crime_fiction and not CRIME_FICTION_MATCH.search(metadata + ' ' + body):
                    continue
                if match_all and not all(re.search(r'\b' + term, metadata + ' ' + body)
                                         for term in needles if term not in ('detektiv', 'krimi')):
                    continue
                score = sum(5 * metadata.count(n) + min(20, body.count(n)) for n in needles)
                if needles and not score and not isbn:
                    continue
                ranked.append((score, record, text))
            ranked.sort(key=lambda row: -row[0])
            return {'query': query, 'catalog_count': len(records), 'count': len(ranked),
                    'items': [dict(row[1]) for row in ranked[:MAX_RESULTS]]}

    def detail(self, item_id, offset=0, digest=''):
        if not isinstance(item_id, str) or not ITEM_ID.fullmatch(item_id) or type(offset) is not int or offset < 0:
            raise ValueError('Neplatná položka nebo část textu.')
        with self.lock:
            record = next((r for r in self._records() if r[0]['id'] == item_id), None)
            if record is None:
                raise ValueError('Položka už v knihovně není.')
            item, text, _, _ = record
            sha = hashlib.sha256(text.encode()).hexdigest()
            if (offset and not digest) or (digest and digest != sha) or offset > len(text):
                raise ValueError('Text se změnil. Otevři položku znovu od začátku.')
            end = min(len(text), offset + PAGE_CHARS)
            return {'ok': True, 'item': dict(item), 'text': text[offset:end], 'offset': offset,
                    'next_offset': end, 'more': end < len(text), 'total_chars': len(text), 'sha256': sha}

    def set_visit_state(self, item_id, visit_state, expected_state):
        from app.article_archive import set_place_visit_state
        return set_place_visit_state(article_id=item_id, visit_state=visit_state,
                                     expected_state=expected_state, archive_root=self.root)

    def source_duplicates(self, url):
        from app.article_archive import load_article_registry, shared_save_url_key
        if not safe_url(url):
            raise ValueError('Zadej platnou adresu článku bez přihlašovacích údajů.')
        with self.lock:
            self._records()
            key = shared_save_url_key(url)
            return [item.to_summary() for item in load_article_registry(self.root)
                    if key in {shared_save_url_key(item.source_url), shared_save_url_key(item.canonical_url)}][:12]

    def save_source(self, url, category, operation_id, visit_state='unknown'):
        from app.article_archive import archive_shared_chat_url
        return archive_shared_chat_url(url=url, category=category, operation_id=operation_id, visit_state=visit_state, archive_root=self.root)

    def text_duplicates(self, text):
        from app.article_archive import load_article_registry, normalize_manual_text
        if not isinstance(text, str) or not text.strip() or len(text) > 120000:
            raise ValueError('Vlož text o délce nejvýše 120 000 znaků.')
        with self.lock:
            ids = {record['id'] for record, stored, _, _ in self._records()
                   if normalize_manual_text(stored) == normalize_manual_text(text)}
            return [item.to_summary() for item in load_article_registry(self.root) if item.id in ids][:12]

    def save_text(self, title, text, category, operation_id, visit_state='unknown', source_url=''):
        from app.article_archive import archive_shared_chat_text
        return archive_shared_chat_text(title=title, text=text, category=category,
                                        operation_id=operation_id, visit_state=visit_state, source_url=source_url, archive_root=self.root)

    def saved_operation(self, operation_id):
        registry = self.root / 'registry.jsonl'
        if not registry.exists():
            return None
        with self.lock:
            self._records()
            rows = [json.loads(line) for line in registry.read_text(encoding='utf-8').splitlines() if line.strip()]
            matches = [row for row in rows if row.get('source_operation_id') == operation_id]
            if len(matches) > 1:
                raise ValueError('Výsledek uložení nelze jednoznačně ověřit.')
            return article_item_from_raw(matches[0]).to_summary() if matches else None

    def prepare_librarian(self, question):
        topic = _book_topic(question)
        request = fold(question)
        wanted_articles = bool(ARTICLE_REQUEST.search(request) and not NO_ARTICLES.search(request))
        if not wanted_articles:
            topic = re.sub(r"[, ]+bez\s+(?:(?:odborných|vědeckých)\s+)?(?:článků|studií)$", "", topic, flags=re.IGNORECASE)
        crime_fiction = bool(CRIME_FICTION.search(fold(topic)))
        wanted_books = 'books' in categories(question) or (crime_fiction and not wanted_articles)
        if crime_fiction and not wanted_articles:
            topic = CRIME_FICTION.sub('detektivky', topic)
        include_books = wanted_books or not wanted_articles
        include_articles = wanted_articles
        scopes = ([frozenset({'books'})] if include_books else []) + ([ARTICLE_CATEGORIES] if include_articles else [])
        catalog_categories = set().union(*scopes)
        records, home_books, items = [], [], []
        catalog_available = False
        if topic and (self.root / 'registry.jsonl').is_file():
            try:
                with self.lock:
                    records = [row for row in self._records() if row[0]['category'] in catalog_categories]
                    home_books = [row[0] for row in records if row[0]['category'] == 'books']
                    for allowed in scopes:
                        items.extend(self.search(topic, allowed_categories=allowed,
                                                 crime_fiction=crime_fiction,
                                                 match_all=allowed == ARTICLE_CATEGORIES)['items'][:6])
                catalog_available = True
            except (OSError, ValueError):
                pass
        web_status = 'need_topic'
        web_books = []
        if topic and not include_books:
            web_status = 'articles'
        elif topic:
            try:
                web_books = search_public_books(topic)
                if crime_fiction:
                    web_books = [book for book in web_books if CRIME_FICTION_MATCH.search(fold(
                        ' '.join((book['title'], book['description'], book.get('subjects', '')))))]
                web_status = 'found' if web_books else 'empty'
            except BookIsbnLookupError:
                web_status = 'unavailable'
        public = _group_public_books(web_books, home_books, catalog_available)
        known = {item['id'] for item in items}
        owned_ids = {row['local_id'] for row in public}
        items = [*items, *(dict(book) for book in home_books if book['id'] in owned_ids - known)][:MAX_RESULTS]
        visible = {item['id'] for item in items}
        for row in public:
            if row['local_id'] not in visible:
                row['local_id'] = ''
        notice = ('Napiš téma, autora nebo název.' if not topic else
                  'Domácí katalog se nepodařilo načíst.' if not catalog_available else
                  'Domácí katalog k tomuto dotazu nenašel žádnou položku.' if not items else '')
        librarian = {'topic': topic, 'web_status': web_status, 'catalog_available': catalog_available,
                     'public_books': public}
        excerpts = {row[0]['id']: row[1][:1600] for row in records if row[0]['id'] in visible}
        sources = [{'reference': i, 'title': item['title'], 'kind': item['category_label'],
                    'author': item['book_author'], 'year': item['book_publication_year'],
                    'source_url': item['source_url'], 'stored_excerpt': excerpts.get(item['id'], '')}
                   for i, item in enumerate(items, 1)]
        return {'query': topic, 'catalog_count': len(records) if catalog_available else None,
                'items': items, 'count': len(items), 'notice': notice, 'selected_id': '', 'librarian': librarian,
                'model_context': {**librarian, 'public_books': [
                    {key: value for key, value in book.items() if key not in ('book_location', 'cover_url', 'image')}
                    for book in public], 'home_sources': sources, 'notice': notice,
                                  'public_article_topic': topic if wanted_articles else ''}}

    def prepare(self, text, previous):
        value = fold(text)
        follow = bool(previous.get('items')) and bool(re.search(r'\b(?:otevri|ukaz|zobraz|tom|toho|autor\w*|anotac\w*|shrn\w*|vysvet\w*|pokrac\w*)\b', value))
        active = bool(categories(text) or re.search(r'\b(?:knihovn\w*|clan\w*|ulozen\w*|doporuc\w*|najdi|vyhledej|hledam)\b', value) or follow)
        if not active:
            return None
        opening = bool(re.match(r'\s*(?:prosim\s+)?(?:otevri|ukaz|zobraz)\b', value))
        references = previous.get('items', []) if follow else []
        ordinal = re.search(r'\b(prvni|druhy|druhou|druha|treti|ctvrty|paty|posledni|[1-9][0-9]?)\b', value)
        wanted = categories(text)
        candidates = [item for item in references if not wanted or item['category'] in wanted]
        selected = ''
        if opening and ordinal and references:
            word = ordinal.group(1)
            index = {'prvni': 0, 'druhy': 1, 'druhou': 1, 'druha': 1, 'treti': 2, 'ctvrty': 3, 'paty': 4, 'posledni': len(references)-1}.get(word, int(word)-1 if word.isdigit() else -1)
            if 0 <= index < len(references):
                if not wanted or references[index]['category'] in wanted:
                    selected = references[index]['id']
            result = {k: previous[k] for k in ('query', 'catalog_count', 'count', 'items')}
        elif follow and (not terms(text) or previous.get('selected_id') and not wanted and not opening):
            result = {k: previous[k] for k in ('query', 'catalog_count', 'count', 'items')}
            selected = previous.get('selected_id', '')
            if opening and len(candidates) == 1:
                selected = candidates[0]['id']
        else:
            recommend_places = bool(re.search(r'\b(?:doporuc\w*|tip\w*)\b', value) and 'travel_places' in wanted)
            result = self.search(text, exclude_visited=recommend_places)
            if opening and len(result['items']) == 1:
                selected = result['items'][0]['id']
        result.update(selected_id=selected, notice='')
        if opening and not selected:
            result['notice'] = 'Vyber konkrétní položku nebo její číslo; nejasný odkaz nic neotevřel.'
        context = []
        with self.lock:
            records = {r[0]['id']: r for r in self._records()}
            if selected and selected not in records:
                selected = ''
                result.update(selected_id='', notice='Položka už v knihovně není. Vyhledej ji znovu.')
            for number, item in enumerate(result['items'], 1):
                record = records.get(item['id'])
                if record is None:
                    continue
                stored = record[1]
                limit = CONTEXT_CHARS if selected == item['id'] else 3500
                context.append({**item, 'reference': number, 'text': stored[:limit],
                                'text_truncated': len(stored) > limit})
        result['model_context'] = {'catalog_count': result['catalog_count'], 'match_count': result['count'],
                                   'selected_id': selected, 'notice': result['notice'], 'sources': context}
        return result


READER = LibraryReader()
