"""Read-only, bounded corroboration of one native WhatsApp operation.

No UI, dispatch, retry or relay calls. Match only a newly inserted outgoing
record in the already authorized live conversation, never an exported chat.
"""
import hashlib
import io
import math
from pathlib import Path
import sqlite3

from PIL import Image, ImageChops, ImageStat, JpegImagePlugin

from app.personal_connector import ConnectorError
from app.personal_connector_media_files import checked_file, local_stamp, media_folders
from app.personal_connector_search import APPLE_EPOCH, _history
from app.personal_connector_whatsapp import fingerprint

# Only this Mac client was physically compared against an acknowledged outbound
# message. Its internal codes are not a portable read/delivery indicator.
CLIENT = '26.49.74'
RECHECK_SECONDS = 120
UNAVAILABLE = (ConnectorError, OSError, sqlite3.Error, TypeError, ValueError, KeyError, OverflowError)


def _grant(config, body):
    who = body['recipient']
    grant = config.get('wa_search', {}).get(who['contact_id'])
    if (not config['enabled'] or not grant or not grant.get('nonce') or not who.get('phone')
            or who.get('kind') == 'group' or grant.get('kind') == 'group'
            or grant.get('revision') != who['revision']
            or (body['attachments'] and not grant.get('media_nonce'))):
        return None
    return grant


def _same_store(grant, identity):
    return grant['store'] == identity['store'] and grant['chat'] == identity['chat']


def capture(config, body, version):
    """Opaque grant pin and pre-effect high water mark. Never read old messages."""
    if version != CLIENT:
        return None
    try:
        grant = _grant(config, body)
        if grant:
            with _history(body['recipient']['phone']) as (db, identity):
                if _same_store(grant, identity):
                    last = db.execute('SELECT COALESCE(MAX(Z_PK),0) FROM ZWAMESSAGE').fetchone()[0]
                    if type(last) is int and last >= 0:
                        return {'version': version, 'scope': fingerprint(grant), 'last': last}
    except UNAVAILABLE:
        pass
    return None


def _compressed_photo(item, raw, encoded):
    """Corroborate only the observed 26.49.74 progressive JPEG profile.

    Never a standalone identity check. The caller requires the verified
    preview, original grant, successful single press and unique history ACK.
    No registration, resizing, perceptual hashes or arbitrary JPEG profiles.
    """
    if (len(raw) != item['size_bytes'] or hashlib.sha256(raw).hexdigest() != item['sha256']
            or not encoded.endswith(b'\xff\xd9')):
        return False
    try:
        with Image.open(io.BytesIO(raw), formats=('PNG','JPEG')) as source, \
                Image.open(io.BytesIO(encoded), formats=('JPEG',)) as result:
            w, h = source.size
            if (min(w, h) < 96 or max(w, h) > 8192 or w*h > 16_000_000 or result.size != source.size
                    or getattr(source, 'n_frames', 1) != 1 or getattr(result, 'n_frames', 1) != 1
                    or source.getexif().get(274, 1) != 1 or source.mode not in ('RGB', 'RGBA')
                    or 'transparency' in source.info
                    or result.mode != 'RGB' or not result.info.get('progressive')
                    or JpegImagePlugin.get_sampling(result) != 2
                    or [entry[0] for entry in result.applist] != ['APP0']):
                return False
            if source.mode == 'RGBA' and source.getextrema()[3] != (255, 255):
                return False
            rgb = source.convert('RGB')
            if max(ImageStat.Stat(rgb).stddev) < 10:
                return False
            reference = io.BytesIO()
            rgb.save(reference, 'JPEG', quality=75, subsampling=2, progressive=True)
            with Image.open(reference) as expected:
                if expected.quantization != result.quantization:
                    return False
                delta = ImageChops.difference(expected, result)
                # Bound channel error globally, in each 8x8 block and at
                # every pixel, including a small edit in an otherwise flat area.
                return (max(ImageStat.Stat(delta).rms) <= 1.5
                        and all(peak <= 24 for _, peak in delta.getextrema())
                        and all(peak <= 7 for _, peak in delta.reduce(8).getextrema()))
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
        return False


def _media_matches(db, rows, body, grant, *, clipboard=False, original=None):
    items = body['attachments']
    expected = {item['sha256']: item for item in items}
    if len(expected) != len(items):
        return False
    folders = media_folders(body['recipient']['phone'], grant)
    # 26.49.74 can store a document's basename without its extension in
    # ZTEXT. Its complete filename is then in ZAUTHORNAME, not the caption.
    has_filename = any(col[1] == 'ZAUTHORNAME' for col in db.execute('PRAGMA table_info(ZWAMEDIAITEM)'))
    filename = 'ZAUTHORNAME' if has_filename else 'NULL'
    captions = []
    for row in rows:
        meta = db.execute(f"""
            SELECT ZTITLE, ZMEDIALOCALPATH, ZFILESIZE, {filename} FROM ZWAMEDIAITEM
            WHERE ZMESSAGE=? AND Z_PK=?
        """, (row[0], row[9])).fetchall()
        if len(meta) != 1 or row[7] not in (1, 2, 8):
            return False
        title, path, size, full_name = meta[0]
        if type(size) is not int or size <= 0:
            return False
        if clipboard:
            caption = '' if title is None else title
            if (row[7] != 1 or row[8] not in (None, '') or caption != body['text']
                    or size > 25*1024*1024 or original is None):
                return False
        elif size not in {item['size_bytes'] for item in expected.values()}:
            return False
        stamp = local_stamp(path, size, folders)
        if not stamp:
            return False
        with checked_file(path, size, folders, stamp) as source:
            if clipboard:
                item = items[0]
                data = original(item)
                actual = source.read(size+1)
                if not data or len(actual) != size:
                    return False
                if actual == data:
                    return len(data) == item['size_bytes'] and hashlib.sha256(data).hexdigest() == item['sha256']
                return _compressed_photo(item, data, actual)
            digest = hashlib.file_digest(source, 'sha256').hexdigest()
        item = expected.pop(digest, None)
        if not item or item['size_bytes'] != size:
            return False
        # The Mac adapter sends via Document to preserve original bytes.
        # Native photo/video rows are acceptable only if still byte-identical.
        if row[7] != 8 and row[7] != {'photo': 1, 'video': 2}.get(item['kind']):
            return False
        labels = [v for v in (row[8], title) if v not in (None, '')]
        if row[7] == 8:
            name = item['name']
            if full_name not in (None, ''):
                if full_name != name or row[8] not in (name, Path(name).stem):
                    return False
                labels = [title] if title not in (None, '') else []
            elif name in labels:
                labels.remove(name)
            else:
                return False
        captions.extend(labels)
    return not expected and captions == ([body['text']] if body['text'] else [])


def verify(config, body, pin, started, ended, now, *, original=None):
    """Require one unambiguous batch. Never infer delivery from a DB code."""
    try:
        grant = _grant(config, body)
        if (not grant or not pin or pin['version'] != CLIENT or pin['scope'] != fingerprint(grant)
                or type(pin['last']) is not int or pin['last'] < 0
                or not started <= ended <= started + 65 or not ended <= now <= ended + RECHECK_SECONDS):
            return False
        expected = len(body['attachments']) or 1
        clipboard = 'photo_pressed_at' in pin
        upper = ended
        if clipboard:
            pressed = pin['photo_pressed_at']
            if (type(pressed) is not float or not started <= pressed <= ended
                    or len(body['attachments']) != 1 or body['attachments'][0]['kind'] != 'photo'):
                return False
            # The native command may return before the row becomes visible.
            # A delayed ACK can arrive later, but creation must follow the press.
            upper = min(now, pressed + 8)
        with _history(body['recipient']['phone']) as (db, identity):
            if not _same_store(grant, identity):
                return False
            # Include even failed/partial outgoing items when checking uniqueness.
            rows = db.execute("""
                SELECT Z_PK, ZSTANZAID, ZMESSAGEDATE, ZSENTDATE, ZMESSAGEERRORSTATUS,
                       ZMESSAGESTATUS, ZGROUPMEMBER, ZMESSAGETYPE, ZTEXT, ZMEDIAITEM
                FROM ZWAMESSAGE WHERE ZCHATSESSION=? AND Z_PK>? AND ZISFROMME=1
                  AND ZMESSAGEDATE BETWEEN ? AND ? ORDER BY Z_PK LIMIT ?
            """, (identity['chat'], pin['last'], started - APPLE_EPOCH,
                  upper - APPLE_EPOCH, expected + 1)).fetchall()
            if len(rows) != expected or len({r[1] for r in rows}) != expected:
                return False
            for row in rows:
                _, stanza, created, sent, error, status, member, *_ = row
                if ((clipboard and created < pressed - APPLE_EPOCH)
                        or not isinstance(stanza, str) or not stanza.strip() or error != 0
                        or status not in (6, 8) or member is not None
                        or not math.isfinite(sent) or not created <= sent <= now - APPLE_EPOCH):
                    return False
            if body['attachments']:
                return _media_matches(db, rows, body, grant, clipboard=clipboard, original=original)
            return rows[0][7] == 0 and bool(body['text']) and rows[0][8] == body['text']
    except UNAVAILABLE:
        return False
