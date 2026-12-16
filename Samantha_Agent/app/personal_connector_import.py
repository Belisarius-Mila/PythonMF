"""One-use, recipient-bound ChatGPT imports. Never persist a download credential."""
import base64
from datetime import datetime
import hashlib
import hmac
import http.client
import io
import json
import os
from pathlib import Path
import re
import secrets
import ssl
import stat
import time
from urllib.parse import urlsplit, parse_qs, unquote
import zipfile

import certifi

from app.file_persistence import FileLockTimeoutError, exclusive_file_lock
from app.personal_connector import ConnectorError, MAX_BYTES, REFERENCE_TTL
from app.personal_connector_files import grant
from app.personal_connector_policy import recipient

HOST = 'files.oaiusercontent.com'
LEGACY_FILE_ID = re.compile(r'file[-_][a-zA-Z0-9_-]{1,180}')
OPAQUE_FILE_ID = re.compile(r'[A-Za-z0-9_-][A-Za-z0-9._~-]{7,255}')
KINDS = {
    'photo': {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.heic': 'image/heic', '.webp': 'image/webp'},
    'video': {'.mp4': 'video/mp4', '.mov': 'video/quicktime', '.m4v': 'video/x-m4v'},
    'document': {'.pdf': 'application/pdf', '.txt': 'text/plain',
                 '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                 '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                 '.pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation'},
}
TYPES = {ext: (kind, mime) for kind, entries in KINDS.items() for ext, mime in entries.items()}
TOKEN = re.compile(r'[A-Za-z0-9_-]{43}')
DIRECTORY = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW


def fail(code='INVALID_FILE'):
    raise ConnectorError(code, 'Soubor z ChatGPT nebyl ověřen.')


def permission(config):
    item = config.get('wa_send', {}).get('directories', {}).get('chatgpt', {})
    return item if config.get('enabled') and config['generation'] == item.get('generation') else {}


class ImportChannel:
    """The paired worker owns the only decryption key. Restart invalidates waiting URLs."""
    def __init__(self):
        self.key = None

    def advertise(self, config):
        epoch = permission(config).get('epoch')
        if not epoch:
            self.key = None
            return {}
        from cryptography.hazmat.primitives.asymmetric import rsa
        from cryptography.hazmat.primitives import serialization
        if self.key is None:
            self.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        der = self.key.public_key().public_bytes(serialization.Encoding.DER,
                                                serialization.PublicFormat.SubjectPublicKeyInfo)
        return {'import_key': {'spki': base64.b64encode(der).decode(), 'epoch': epoch}}

    def receive(self, whatsapp, job):
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import padding
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        from cryptography.exceptions import InvalidTag
        if self.key is None:
            fail('IMPORT_UNAVAILABLE')
        try:
            envelope = job['args']
            if set(envelope) != {'key', 'iv', 'data'} or len(json.dumps(envelope)) > 20000:
                fail('INVALID_ARGUMENTS')
            wrapped, iv, data = (base64.b64decode(envelope[k], validate=True) for k in ('key', 'iv', 'data'))
            key = self.key.decrypt(wrapped, padding.OAEP(padding.MGF1(hashes.SHA256()), hashes.SHA256(), None))
            aad = f"{job['id']}|{job['expires_at']}".encode()
            args = json.loads(AESGCM(key).decrypt(iv, data, aad))
        except (ValueError, TypeError, InvalidTag):
            fail('IMPORT_UNAVAILABLE')
        return ingest(whatsapp, args, job['expires_at'])


# No static account is enabled. Regional candidates require independent proof.
APPROVED_BLOB_HOST = ''
# SHA-256 of the lowercase tenant GUID in the issuer of Microsoft's public
# https://login.microsoftonline.com/openai.com/v2.0/.well-known/openid-configuration
# Revalidate this pin independently of any file URL before changing it.
_ISSUER_PIN = 'c239d6096cbcdf2b605df3f1afc41fb00a1dc3d39d4fb58cf73ba08f24b2474d'
_REGIONAL = re.compile(r'oaisdmntpr([a-z0-9]{1,14})\.blob\.core\.windows\.net')
_PROBE_PATH = '/files/00000000-0000-0000-0000-000000000000/raw'
_BEARER = re.compile(
    r'Bearer +authorization_uri=https://login\.microsoftonline\.com/([a-fA-F0-9-]{36})/oauth2/authorize'
    r',? +resource_id=https://storage\.azure\.com/?', re.ASCII)
_BLOB_FIELDS = frozenset(('sv sr sp se sig st spr sip skoid sktid skt ske sks skv scid '
                          'rscc rscd rsce rscl rsct').split())
_DELEGATE_KEYS = frozenset(('skoid', 'sktid', 'skt', 'ske', 'sks', 'skv'))
_GUID = re.compile(r'[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}', re.ASCII | re.I)


def _approved_blob(host):
    return host == APPROVED_BLOB_HOST and bool(re.fullmatch(r'[a-z0-9]{3,24}\.blob\.core\.windows\.net', host))


def _blob_time(value):
    if not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,7})?Z', value, re.ASCII):
        fail('INVALID_SOURCE')
    try:
        return datetime.fromisoformat(value[:-1] + '+00:00').timestamp()
    except (ValueError, OverflowError, OSError):
        raise ConnectorError('INVALID_SOURCE', 'Neplatná doba přístupu.') from None


def _blob_version(value):
    if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', value):
        return False
    try:
        datetime.fromisoformat(value)
    except ValueError:
        return False
    return True


def _check_delegation(fields, now, end):
    if not _DELEGATE_KEYS.intersection(fields) and 'scid' not in fields:
        return
    if (not _DELEGATE_KEYS.issubset(fields) or not _GUID.fullmatch(fields['skoid'])
            or not _GUID.fullmatch(fields['sktid']) or fields['sks'] != 'b'
            or not _blob_version(fields['skv']) or min(fields['sv'], fields['skv']) < '2018-11-09'):
        fail('INVALID_SOURCE')
    # scid only correlates audits. It cannot identify either the file or a trusted host.
    if 'scid' in fields and (fields['sv'] < '2020-02-10' or not _GUID.fullmatch(fields['scid'])):
        fail('INVALID_SOURCE')
    start_key, end_key = _blob_time(fields['skt']), _blob_time(fields['ske'])
    if not start_key <= now < end <= end_key or end_key - start_key > 7 * 86400:
        fail('INVALID_SOURCE')


def _issuer_matches(tenant):
    return bool(_GUID.fullmatch(tenant)) and hmac.compare_digest(
        hashlib.sha256(tenant.lower().encode('ascii')).hexdigest(), _ISSUER_PIN)


def _check_blob(parts, source_id, *, regional=False):
    # A blob SAS covers the canonical resource. Do not bind through query parameters.
    _, container, *segments = parts.path.split('/')
    if (not LEGACY_FILE_ID.fullmatch(source_id)
            or not re.fullmatch(r'[a-z0-9][a-z0-9-]{1,61}[a-z0-9]', container) or '--' in container
            or not segments or any(not re.fullmatch(r'[-A-Za-z0-9_.~]+', s) or s.endswith('.') for s in segments)):
        fail('INVALID_SOURCE')
    if regional and container != 'files':
        fail('INVALID_SOURCE')
    if regional or (container == 'files' and any(_GUID.fullmatch(s) for s in segments)):
        # Compare all 128 bits in order. Never infer a missing ID, use a substring,
        # or fall back to another marker appended to a conflicting UUID route.
        if (len(segments) != 2 or segments[1] != 'raw' or not _GUID.fullmatch(segments[0])
                or not re.fullmatch(r'file_[0-9a-f]{32}', source_id)
                or segments[0].replace('-', '') != source_id[5:]):
            fail('FILE_CHANGED')
    else:
        markers = [s for s in segments if s.lower().startswith(('file_', 'file-'))]
        if len(markers) != 1 or not (markers[0] == source_id or
                (markers[0] == segments[-1] and re.fullmatch(re.escape(source_id) + r'\.[A-Za-z0-9]{1,8}', markers[0]))):
            fail('FILE_CHANGED')
    fields = {}
    for pair in parts.query.split('&'):
        key, _, raw = pair.partition('=')
        if key not in _BLOB_FIELDS or key in fields or not raw or re.search(r'%(?![a-fA-F0-9]{2})', raw):
            fail('INVALID_SOURCE')
        try:
            value = unquote(raw, errors='strict')
        except UnicodeDecodeError:
            raise ConnectorError('INVALID_SOURCE', 'Neplatný parametr přístupu.') from None
        if re.search(r'[\x00-\x1f\x7f]', value):
            fail('INVALID_SOURCE')
        fields[key] = value
    if (fields.get('sp') != 'r' or fields.get('sr') != 'b' or fields.get('spr', 'https') != 'https'
            or not _blob_version(fields.get('sv', ''))
            or not re.fullmatch(r'[A-Za-z0-9+/]{42}[AEIMQUYcgkosw048]=', fields.get('sig', ''))):
        fail('INVALID_SOURCE')
    now = time.time()
    start = _blob_time(fields['st']) if 'st' in fields else now
    end = _blob_time(fields.get('se', ''))
    if not start <= now < end or end - start > 86400:
        fail('INVALID_SOURCE')
    _check_delegation(fields, now, end)
    if regional and not _issuer_matches(fields.get('sktid', '')):
        fail('BLOB_TENANT_MISMATCH')


def _source(file):
    if (not isinstance(file, dict) or set(file) - {'download_url', 'file_id', 'file_name', 'mime_type'}
            or not all(isinstance(v, str) for v in file.values())):
        fail('INVALID_ARGUMENTS')
    source_id = file.get('file_id', '')
    legacy = LEGACY_FILE_ID.fullmatch(source_id)
    if not legacy and (not OPAQUE_FILE_ID.fullmatch(source_id) or '..' in source_id
                       or source_id.lower() == 'chat_upload'):
        fail('INVALID_ARGUMENTS')
    url = file.get('download_url', '')
    if (not url.startswith('https://') or len(url) > 8192
            or re.search(r'[^\x21-\x7e]|[\\#]', url)):
        fail('INVALID_SOURCE')
    host, slash, _ = url[8:].partition('/')
    pinned = _approved_blob(host)
    regional = not pinned and bool(_REGIONAL.fullmatch(host))
    blob = pinned or regional
    if not slash or not (host == HOST or blob):
        fail('INVALID_SOURCE')
    parts = urlsplit(url)
    if parts.netloc != host or not parts.query or parts.path.startswith('//'):
        fail('INVALID_SOURCE')
    name = file.get('file_name', '')
    if name and (len(name) > 255 or name.startswith('.') or re.search(r'[\\/:\x00-\x1f\x7f]', name)
                 or Path(name).suffix.lower() not in TYPES):
        fail()
    if blob:
        _check_blob(parts, source_id, regional=regional)
        return (parts.netloc, parts.path + '?' + parts.query)
    # Validate the sealed reference independently. Decode only to compare,
    # leaving the exact signed request target intact for HTTPS.
    query = parse_qs(parts.query, keep_blank_values=True)
    ids = query.get('id', []) + query.get('file_id', [])
    segments = parts.path.split('/')
    try:
        first = unquote(segments[1], errors='strict')
    except UnicodeDecodeError:
        fail('INVALID_SOURCE')
    if (re.search(r'%(?![a-fA-F0-9]{2})', segments[1]) or re.search(r'[\\/]', first)
            or any(re.fullmatch(r'(?:\.|%2[eE]){1,2}', segment) for segment in segments)):
        fail('INVALID_SOURCE')
    route = first in ('', 'download', 'content', 'raw') and len(segments) == 2
    if (first.startswith(('file-', 'file_')) or (len(segments) > 2 and segments[2] == 'raw')
            or (not legacy and not route)):
        ids.append(first)
    if (not legacy and not ids) or any(value != source_id for value in ids):
        fail('FILE_CHANGED')
    return parts.path + '?' + parts.query


def _https(host):
    # Framework Python on macOS may have no default CA store. No trust bypass.
    return http.client.HTTPSConnection(host, timeout=8, context=ssl.create_default_context(cafile=certifi.where()))


def _check_authority(conn):
    # Anonymous Microsoft Entra authority discovery. Never include a real file ID,
    # signature, user-supplied path, Authorization header or caller cookies.
    conn.request('HEAD', _PROBE_PATH, headers={'x-ms-version': '2023-11-03'})
    with conn.getresponse() as response:
        challenge = response.headers.get_all('WWW-Authenticate', [])
        if response.status != 401 or len(challenge) != 1:
            fail('BLOB_ORIGIN_UNVERIFIED')
        match = _BEARER.fullmatch(challenge[0])
        if not match or not _issuer_matches(match[1]):
            fail('BLOB_ORIGIN_UNVERIFIED')


def _regional_connection(host):
    # A matching prefix permits only these anonymous checks, never a download.
    region = _REGIONAL.fullmatch(host)
    if not region:
        fail('INVALID_SOURCE')
    companion = _https('sdmntpr' + region[1] + '.oaiusercontent.com')
    try:
        _check_authority(companion)
    finally:
        companion.close()
    conn = _https(host)
    try:
        _check_authority(conn)
        if conn.sock is None:
            fail('BLOB_ORIGIN_UNVERIFIED')
        conn.auto_open = False  # Never silently reconnect after checking the peer.
        return conn
    except Exception:
        conn.close()
        raise


def _download(path, *, before_get=None):
    # Direct TLS. No cookies, proxy, redirects, URL logs or relay credentials.
    blob = isinstance(path, tuple)
    host = HOST
    regional = False
    if blob:
        host, path = path
        if not _approved_blob(host):
            if not _REGIONAL.fullmatch(host) or before_get is None:
                fail('INVALID_SOURCE')
            regional = True
    conn = None
    start = time.monotonic()
    try:
        conn = _regional_connection(host) if regional else _https(host)
        if regional:
            before_get()
        conn.request('GET', path, headers={'Accept-Encoding': 'identity'})
        with conn.getresponse() as response:
            if response.status != 200 or response.getheader('Content-Encoding', 'identity') != 'identity':
                fail('DOWNLOAD_UNAVAILABLE')
            if blob and response.getheader('x-ms-blob-type') != 'BlockBlob':
                fail('DOWNLOAD_UNAVAILABLE')
            length = response.getheader('Content-Length')
            if length is None and not response.chunked:
                fail('DOWNLOAD_UNAVAILABLE')
            if length is not None and not 0 < int(length) <= MAX_BYTES:
                fail('RESOURCE_LIMIT')
            raw = bytearray()
            while True:
                chunk = response.read1(min(65536, MAX_BYTES + 1 - len(raw)))
                if time.monotonic() - start > 25:
                    fail('DOWNLOAD_UNAVAILABLE')
                if not chunk:
                    break
                raw.extend(chunk)
                if len(raw) > MAX_BYTES:
                    fail('RESOURCE_LIMIT')
            if not raw or (length is not None and int(length) != len(raw)):
                fail('FILE_CHANGED')
            md5 = response.getheader('Content-MD5') if blob else None
            if md5 is not None:
                # Optional transport integrity only. The stored digest is SHA-256.
                checksum = base64.b64encode(hashlib.md5(raw, usedforsecurity=False).digest()).decode('ascii')
                if not md5.isascii() or not hmac.compare_digest(md5, checksum):
                    fail('FILE_CHANGED')
            return raw, response.getheader('Content-Type', '')
    except ConnectorError:
        raise
    except (OSError, ValueError, http.client.HTTPException):
        raise ConnectorError('DOWNLOAD_UNAVAILABLE', 'Soubor z ChatGPT není dostupný.') from None
    finally:
        if conn is not None:
            conn.close()


def _format(file, raw, header):
    mimes = {m.lower().split(';')[0].strip() for m in (file.get('mime_type', ''), header)}
    mimes -= {'', 'application/octet-stream'}
    ext = Path(file.get('file_name', '')).suffix.lower()
    if not ext:
        ext = next((e for e, (_, mime) in TYPES.items() if mime in mimes), '')
    if not ext:
        ext = next((e for prefix, e in [(b'\x89PNG\r\n\x1a\n', '.png'), (b'\xff\xd8\xff', '.jpg'),
                                        (b'%PDF-', '.pdf')] if raw.startswith(prefix)), '')
    if not ext and raw.startswith(b'RIFF') and raw[8:12] == b'WEBP':
        ext = '.webp'
    if ext not in TYPES or mimes - {TYPES[ext][1]}:
        fail()
    return ext, TYPES[ext][0]


def _document(ext, raw):
    # Additional checks for untrusted imports before the ordinary SDK format check.
    if ext == '.pdf':
        import pypdfium2
        try:
            with pypdfium2.PdfDocument(bytes(raw)) as pdf:
                if not len(pdf):
                    fail()
        except (ValueError, pypdfium2.PdfiumError):
            fail()
    elif ext in ('.docx', '.pptx', '.xlsx'):
        try:
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                if (len(z.infolist()) > 5000 or sum(i.file_size for i in z.infolist()) > 4 * MAX_BYTES
                        or any(i.flag_bits & 1 or i.compress_type not in (0, 8) for i in z.infolist())
                        or z.testzip() is not None):
                    fail()
        except (OSError, RuntimeError, ValueError, zipfile.BadZipFile):
            fail()


def _cache(pc):
    pc.import_root.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd = os.open(pc.import_root, DIRECTORY)
    info = os.fstat(fd)
    if info.st_uid != os.getuid() or info.st_mode & 0o077:
        os.close(fd)
        fail('FORBIDDEN')
    return fd


def _write(fd, name, data, on_open=None):
    out = os.open(name, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600, dir_fd=fd)
    with os.fdopen(out, 'wb') as stream:
        if on_open:
            on_open(os.fstat(stream.fileno()).st_ino)
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def _check(con, config, epoch, cid, kind=None):
    if permission(config).get('epoch') != epoch or not epoch:
        fail('FILES_DISABLED')
    if kind:
        grant(config, 'chatgpt', kind, config['generation'])
    who = recipient(con, config, cid)
    rule = config['wa_send'].get('recipients', {}).get(cid, {})
    return [cid, who['revision'], rule.get('epoch')]


def ingest(whatsapp, args, deadline):
    pc = whatsapp.connector
    if (not isinstance(args, dict) or set(args) != {'epoch', 'contact_alias', 'file', 'expected_sha256'}
            or not isinstance(args['contact_alias'], str) or not isinstance(args['expected_sha256'], str)
            or not re.fullmatch(r'(?:[0-9a-f]{64})?', args['expected_sha256'])):
        fail('INVALID_ARGUMENTS')
    file, epoch = args['file'], args['epoch']
    path = _source(file)
    cid = whatsapp.find_contact(args['contact_alias'])['contact_id']
    cleanup(pc)
    with pc._db(write=True) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS pc_imports
                       (token TEXT PRIMARY KEY, name TEXT UNIQUE, expires REAL, used INTEGER DEFAULT 0, inode TEXT)""")
        if con.execute('SELECT count(*) FROM pc_imports').fetchone()[0] >= 4:
            fail('RESOURCE_LIMIT')
        config = pc._config(con)
        hint = Path(file.get('file_name', '')).suffix.lower()
        binding = _check(con, config, epoch, cid, TYPES[hint][0] if hint else None)
    if pc.clock() >= deadline:
        fail('EXPIRED')
    if isinstance(path, tuple) and not _approved_blob(path[0]):
        def recheck():
            if pc.clock() >= deadline:
                fail('EXPIRED')
            if _source(file) != path:
                fail('FILE_CHANGED')
            with pc._db() as con:
                if binding != _check(con, pc._config(con), epoch, cid, TYPES[hint][0] if hint else None):
                    fail('CONTACT_CHANGED')
        raw, header = _download(path, before_get=recheck)
    else:
        raw, header = _download(path)
    digest = hashlib.sha256(raw).hexdigest()
    if args['expected_sha256'] and not hmac.compare_digest(args['expected_sha256'], digest):
        fail('FILE_CHANGED')
    ext, kind = _format(file, raw, header)
    grant(config, 'chatgpt', kind, config['generation'])
    if kind == 'document':
        _document(ext, raw)
    token = secrets.token_urlsafe(32)
    name = 'ChatGPT-' + token[:22] + ext
    expires = pc.clock() + REFERENCE_TTL
    # Reserve cleanup metadata durably first, also covering a crash halfway through a write.
    with pc._db(write=True) as con:
        if pc.clock() >= deadline:
            fail('EXPIRED')
        if binding != _check(con, pc._config(con), epoch, cid, kind):
            fail('CONTACT_CHANGED')
        if con.execute('SELECT count(*) FROM pc_imports').fetchone()[0] >= 4:
            fail('RESOURCE_LIMIT')
        con.execute('INSERT INTO pc_imports(token,name,expires) VALUES (?,?,?)', (token, name, expires))
    def remember(inode):
        with pc._db(write=True) as con:
            if not con.execute('UPDATE pc_imports SET inode=? WHERE token=?', (str(inode), token)).rowcount:
                fail('EXPIRED')

    try:
        fd = _cache(pc)
        try:
            _write(fd, name, raw, remember)
            record = pc._read(fd, name, kind=kind)
        finally:
            os.close(fd)
        if record['sha256'] != digest:
            fail('FILE_CHANGED')
        record.update(directory='chatgpt', kind=kind, file_grant=epoch, binding=binding)
        with pc._db(write=True) as con:
            config = pc._config(con)
            if binding != _check(con, config, epoch, cid, kind):
                fail('CONTACT_CHANGED')
            if pc.clock() >= min(expires, deadline):
                fail('EXPIRED')
            con.execute('INSERT INTO refs VALUES (?,?,?,?)',
                        (token, expires, config['generation'], json.dumps(record)))
        return {'state': 'done', 'file_id': token, 'kind': kind, 'size_bytes': len(raw),
                'sha256': digest, 'expires_at': int(expires)}
    except Exception:
        with pc._db(write=True) as con:
            con.execute('UPDATE pc_imports SET expires=0 WHERE token=?', (token,))
        cleanup(pc)
        raise


def verify(pc, con, config, row, expected, include_bytes):
    if row['expires'] <= pc.clock():
        fail('EXPIRED')
    kind, epoch, binding = expected['kind'], expected['file_grant'], expected['binding']
    if (row['generation'] != config['generation']
            or binding != _check(con, config, epoch, binding[0], kind)):
        fail('CONTACT_CHANGED')
    fd = _cache(pc)
    try:
        actual = pc._read(fd, expected['name'], include_bytes=include_bytes, kind=kind)
    finally:
        os.close(fd)
    payload = actual.pop('_bytes', None)
    actual.update(kind=kind, file_grant=epoch, binding=binding)
    if actual != expected:
        fail('FILE_CHANGED')
    if row['expires'] <= pc.clock():
        fail('EXPIRED')
    return dict(actual, directory='chatgpt'), row['expires'], payload


def consume(con, token, binding, contact_id):
    if binding[0] != contact_id:
        fail('CONTACT_CHANGED')
    if not con.execute('UPDATE pc_imports SET used=1 WHERE token=? AND used=0', (token,)).rowcount:
        fail('CONFLICT')


def track_copy(pc, token, request_id, inode):
    # Outside the draft transaction, so a failed multi-file send also leaves cleanup instructions.
    fd = _cache(pc)
    try:
        _write(fd, token + '.copy', f'{request_id}|{inode}'.encode('ascii'))
    finally:
        os.close(fd)


def _remove(fd, name, inode=None):
    try:
        info = os.stat(name, dir_fd=fd, follow_symlinks=False)
        if not stat.S_ISREG(info.st_mode) or (inode is not None and inode != str(info.st_ino)):
            return  # A replacement belongs to someone else.
        os.unlink(name, dir_fd=fd)
    except FileNotFoundError:
        pass


def _purge(pc, fd, token, name, inode):
    if not TOKEN.fullmatch(token) or Path(name).suffix not in TYPES or name != 'ChatGPT-' + token[:22] + Path(name).suffix:
        raise OSError('Invalid cache record')
    marker = token + '.copy'
    try:
        source = os.open(marker, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW, dir_fd=fd)
    except FileNotFoundError:
        source = None
    if source is not None:
        with os.fdopen(source, 'rb') as stream:
            rid, _, copy_inode = stream.read(151).partition(b'|')
        if not re.fullmatch(rb'[A-Za-z0-9_-]{8,128}', rid) or not re.fullmatch(rb'[0-9]{1,20}', copy_inode):
            raise OSError('Invalid copy record')
        try:
            root = os.open(pc.private_root / 'send-spool', DIRECTORY)
            try:
                folder = os.open(rid, DIRECTORY, dir_fd=root)
                try:
                    _remove(folder, name, copy_inode.decode('ascii'))
                finally:
                    os.close(folder)
            finally:
                os.close(root)
        except FileNotFoundError:
            pass
        _remove(fd, marker)
    if inode:
        _remove(fd, name, inode)


def cleanup(pc):
    """No directory traversal. Only remove registered expiring imports under the sender lock."""
    if not pc.database.exists():
        return
    try:
        with pc._db() as con:
            if not con.execute("SELECT 1 FROM sqlite_master WHERE name='pc_imports'").fetchone():
                return
            rows = con.execute('SELECT * FROM pc_imports WHERE expires<=?', (pc.clock(),)).fetchall()
        if not rows:
            return
        with exclusive_file_lock(pc.private_root / 'whatsapp-send', timeout=0):
            fd = _cache(pc)
            try:
                for row in rows:
                    try:
                        _purge(pc, fd, row['token'], row['name'], row['inode'])
                    except OSError:
                        continue
                    with pc._db(write=True) as con:
                        con.execute('DELETE FROM refs WHERE id=?', (row['token'],))
                        con.execute('DELETE FROM pc_imports WHERE token=?', (row['token'],))
            finally:
                os.close(fd)
    except (OSError, FileLockTimeoutError, ConnectorError):
        return
