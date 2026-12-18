"""Private photo index in the existing archive. No dispatch, downloads or media copies."""
from contextlib import contextmanager
import json
import re
import shutil
from typing import NamedTuple

from PIL import Image, ImageOps

from app.personal_connector import ConnectorError
from app.personal_connector_archive import _archive, fetch, permitted, scope
from app.personal_connector_archive_files import available, original
from app.personal_connector_export import digest
from app.personal_connector_groups import scope_error
from app.personal_connector_media_files import checked_file, local_stamp, media_folders
from app.personal_connector_search import APPLE_EPOCH, _alias
from app.personal_connector_visual_model import BATCH, MODEL, SIDE, SIZE, encode, unpack


class PhotoEntry(NamedTuple):
    stamp: tuple
    sha: str
    vector: bytes | None = None


def _exists(db):
    return db is not None and db.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='photo_vectors'").fetchone()


def _read(db, grant, *, vectors):
    if not _exists(db):
        return {}
    fields = 'id, stamp, sha, vector' if vectors else 'id, stamp, sha'
    rows = db.execute(f'SELECT {fields} FROM photo_vectors WHERE channel=? AND model=? AND length(vector)=?',
                      (scope(grant,True), MODEL, SIZE))
    return {key: PhotoEntry(tuple(json.loads(stamp)), *rest) for key, stamp, *rest in rows}


def indexed(connector, grant, *, vectors=True):
    if not grant.get('media_nonce'):
        return {}
    with _archive(connector) as db:
        return _read(db, grant, vectors=vectors)


def query_models(connector, allowed, text):
    """Load encoders before opening the time-limited WhatsApp read transaction."""
    from app.personal_connector_semantics import query_vector
    with _archive(connector) as db:
        channels = [scope(g,True) for _,_,g in allowed.values() if g.get('media_nonce')]
        use_image = _exists(db) and any(db.execute(
            'SELECT 1 FROM photo_vectors WHERE channel=? AND model=? LIMIT 1', (c,MODEL)
        ).fetchone() for c in channels)
        use_text = not use_image or any(db.execute(
            'SELECT 1 FROM features WHERE channel=? LIMIT 1', (c,)
        ).fetchone() for c in channels)
    if not use_image:
        return query_vector(text), None, ''
    try:
        image_query = unpack(encode(text=text)[0])
    except ConnectorError as exc:
        if not use_text or exc.code != 'SEARCH_INDEX_UNAVAILABLE':
            raise
        return query_vector(text), None, ' Obrazový model není dostupný, hledám jen v popisech.'
    try:
        return query_vector(text) if use_text else None, image_query, ''
    except ConnectorError as exc:
        if exc.code != 'SEARCH_INDEX_UNAVAILABLE':
            raise
        return None, image_query, ' Model popisů není dostupný, hledám jen v obraze.'


def _pixels(source):
    with Image.open(source, formats=('JPEG', 'PNG', 'WEBP', 'HEIF')) as photo:
        if photo.width * photo.height > 32_000_000 or getattr(photo, 'n_frames', 1) != 1:
            raise ValueError('Unsupported image dimensions or animation')
        photo.draft('RGB', (SIDE, SIDE))
        return ImageOps.exif_transpose(photo).convert('RGB').resize(
            (SIDE, SIDE), Image.Resampling.BILINEAR).tobytes()


def _stamp(item, row, folders):
    return available(row) if row else local_stamp(item.relative, item.size, folders)


@contextmanager
def _catalog(connector, key, grant):
    # Both live and imported items use the same permission-bound opaque locator as search.
    from app.personal_connector_media import _items, _locator, _scope
    with _scope(connector, key) as (db, chats, allowed, _, _):
        _, phone, current = allowed[key]
        if current != grant or grant['chat'] not in chats:
            scope_error()
        archived = fetch(connector, grant, True, include_undated=True)
        items = _items(db, grant['chat'], phone is None, 0, 253402300799-APPLE_EPOCH, archived)
        yield media_folders(phone, grant), ((_locator(grant,item,0,row),item,row)
                                           for item,kind,row in items if kind=='photo')


def _select(connector, key, grant, after, limit):
    from app.personal_connector_media import _previewable
    with _archive(connector) as db:
        known = _read(db, grant, vectors=False)
    batch = []
    skipped = cached = 0
    with _catalog(connector, key, grant) as (folders, entries):
        for token, item, row in entries:
            if after:
                if token == after:
                    after = ''
                continue
            if len(batch) == limit:
                return folders, batch, skipped, cached, batch[-1][0]
            stamp = _stamp(item, row, folders) if item.size else None
            if not _previewable(item, 'photo', stamp):
                skipped += 1
            elif token in known and known[token].stamp == stamp:
                cached += 1
            else:
                batch.append((token, item, row, stamp))
        if after:
            scope_error()
    return folders, batch, skipped, cached, ''


def _process(connector, key, grant, folders, batch):
    records, pixels, vectors = {}, {}, {}
    channel = scope(grant, True)
    for token, item, row, stamp in batch:
        if permitted(connector, key) != grant:
            scope_error()
        pending = None
        try:
            with original(row) if row else checked_file(item.relative,item.size,folders,stamp) as source:
                sha = row['sha'] if row else digest(source, item.size)
                if sha not in vectors and sha not in pixels:
                    with _archive(connector) as db:
                        hit = db.execute('SELECT vector FROM photo_vectors WHERE channel=? AND model=? '
                                         'AND sha=? LIMIT 1', (channel, MODEL, sha)).fetchone() if _exists(db) else None
                    if hit and unpack(hit[0]) is not None:
                        vectors[sha] = hit[0]
                    else:
                        source.seek(0)
                        pending = _pixels(source)
            if pending is not None:
                pixels[sha] = pending
            records[token] = stamp, sha
        except (ValueError, OSError, SyntaxError, Image.DecompressionBombError):
            # One damaged or concurrently changed image must not stall the next batch.
            continue
    if pixels:
        if permitted(connector, key) != grant:
            scope_error()
        vectors.update(zip(pixels, encode(images=list(pixels.values())), strict=True))
    if not records:
        return 0
    # Inference runs with no open history transaction. Rebind the current row, file
    # identity and grant before committing. Do not retain features after revocation.
    saved = []
    with _catalog(connector, key, grant) as (current, entries):
        for token, item, row in entries:
            if token not in records:
                continue
            stamp, sha = records.pop(token)
            if _stamp(item, row, current) == stamp:
                saved.append((token, item, row, stamp, sha))
            if not records:
                break
    if not saved:
        return 0
    with _archive(connector, True) as db:
        db.execute('CREATE TABLE IF NOT EXISTS photo_vectors (channel TEXT, id TEXT, model TEXT, '
                   'stamp TEXT, sha TEXT, vector BLOB, PRIMARY KEY(channel,id))')
        db.execute('CREATE INDEX IF NOT EXISTS photo_hash ON photo_vectors(channel,model,sha)')
        for token, item, row, stamp, sha in saved:
            if _stamp(item, row, current) != stamp:
                scope_error()
            db.execute('INSERT OR REPLACE INTO photo_vectors VALUES(?,?,?,?,?,?)',
                       (channel, token, MODEL, json.dumps(stamp), sha, vectors[sha]))
        if permitted(connector, key) != grant:
            scope_error()
    return len(saved)


def analyze_photos(connector, request):
    """Loopback-only bounded operation. The cursor is invalid after any new grant."""
    from app.personal_connector_analysis import _LOCK
    if (set(request) != {'action','alias','media_type','confirmed','limit','after'}
            or request['action'] != 'archive_analyze' or request['media_type'] != 'visual_photo'
            or request['confirmed'] is not True or type(request['limit']) is not int
            or not 1 <= request['limit'] <= BATCH or not isinstance(request['after'], str)
            or not re.fullmatch('(?:[0-9a-f]{32})?', request['after'])):
        raise ConnectorError('INVALID_ARGUMENTS', 'Potvrď výběr fotografií v jednom chatu.')
    key = _alias(request['alias']).casefold()
    grant = permitted(connector,key)
    if not grant.get('media_nonce'):
        raise ConnectorError('MEDIA_DISABLED', 'Přílohy chatu nejsou povolené.')
    if not _LOCK.acquire(blocking=False):
        raise ConnectorError('RESOURCE_LIMIT', 'Jiná analýza už probíhá.')
    try:
        if shutil.disk_usage(connector.private_root).free < 512 * 1024**2:
            raise ConnectorError('RESOURCE_LIMIT', 'Na disku zbývá méně než 512 MiB. Indexování pozastaveno.')
        folders,batch,missing,cached,after = _select(connector,key,grant,request['after'],request['limit'])
        saved = _process(connector,key,grant,folders,batch) if batch else 0
        return dict(indexed=saved, attempted=len(batch), skipped=len(batch)-saved, unavailable=missing,
                    cached=cached, after=after)
    finally:
        _LOCK.release()
