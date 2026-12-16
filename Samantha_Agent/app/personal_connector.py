"""Local, disabled-by-default photo reader for the existing Samantha SDK.

No network, queue, model, content export or WhatsApp sender lives here.
Only the trusted local control surface may change the directory mapping.
"""
from __future__ import annotations

from contextlib import contextmanager
import hashlib
import heapq
import json
import os
from pathlib import Path
import secrets
import sqlite3
import stat
import sys
import time
import warnings

from PIL import Image
from pillow_heif import register_heif_opener

register_heif_opener()
# Keep local directory selection unchanged. WebP is accepted only via an import reference.
IMPORT_ONLY_FORMATS = {'.webp': 'WEBP'}
FORMATS = {'.jpg': 'JPEG', '.jpeg': 'JPEG', '.png': 'PNG', '.heic': 'HEIF'}
MAX_BYTES = 25 * 1024 * 1024
MAX_PIXELS = 40_000_000
MAX_ENTRIES = 10_000
MAX_CANDIDATES = 256
REFERENCE_TTL = 300
# Darwin sys/stat.h. Some Python builds omit stat.SF_DATALESS.
SF_DATALESS = getattr(stat, 'SF_DATALESS', 0x40000000) if sys.platform == 'darwin' else 0
# Only a confirmed dataless -> local transition can round mtime (100 ns
# observed). Fail closed on a shift of a microsecond or more.
MATERIALIZATION_MTIME_LIMIT_NS = 1000
DIRECTORY_CHANGED_MESSAGE = 'Identita povolené složky se změnila. Na Macu znovu potvrď povolenou složku a povol čtení.'
DOWNLOADS_CHANGED_MESSAGE = 'Složka Stažené soubory se změnila. Na Macu odeber a znovu povol přístup ke Staženým souborům.'
DOWNLOADS_DISABLED_MESSAGE = 'Na Macu v Osobním konektoru nejdřív povol čtení ze Stažených souborů.'
PHOTO_DIRECTORIES = ('documents', 'downloads')


class ConnectorError(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def identity(info):
    return [info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns]


def _dataless(info):
    return bool(getattr(info, 'st_flags', 0) & SF_DATALESS)


def _hash_source(source, *, include_bytes=False):
    digest = hashlib.sha256()
    total = 0
    chunks = [] if include_bytes else None
    while chunk := source.read(1024 * 1024):
        total += len(chunk)
        if total > MAX_BYTES:
            raise ConnectorError('RESOURCE_LIMIT', 'Fotografie přesahuje mez 25 MiB.')
        digest.update(chunk)
        if chunks is not None:
            chunks.append(chunk)
    return total, digest.hexdigest(), b''.join(chunks) if include_bytes else None


def _volume_uuid(directory_fd):
    """Fetch the macOS filesystem UUID from the opened directory itself."""
    if sys.platform != 'darwin':
        return None
    import ctypes
    import struct

    try:
        fgetattrlist = ctypes.CDLL(None).fgetattrlist
    except AttributeError:
        return None
    fgetattrlist.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_ulong]
    fgetattrlist.restype = ctypes.c_int
    # Darwin attrlist with ATTR_VOL_INFO | ATTR_VOL_UUID. The reply is its byte
    # length followed by a 16-byte UUID. Reject absent or unsupported values.
    attributes = ctypes.create_string_buffer(struct.pack('=HHIIIII', 5, 0, 0, 0x80040000, 0, 0, 0))
    reply = ctypes.create_string_buffer(20)
    if fgetattrlist(directory_fd, attributes, reply, len(reply), 0) != 0:
        return None
    length = struct.unpack_from('=I', reply)[0]
    uuid = reply.raw[4:]
    return uuid.hex() if length == len(reply) and any(uuid) else None


def _directory_mapping(root):
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        info = os.fstat(fd)
        return {'root': str(root), 'root_identity': [info.st_dev, info.st_ino],
                'root_volume_uuid': _volume_uuid(fd)}
    finally:
        os.close(fd)


def _photo_mapping(config, directory):
    if directory == 'documents':
        return config
    if directory != 'downloads':
        raise ConnectorError('INVALID_ARGUMENTS', 'Neznámá složka fotografií.')
    grant = config.get('downloads')
    if not config['enabled'] or not grant or grant.get('root') != str(Path.home() / 'Downloads'):
        raise ConnectorError('DOWNLOADS_DISABLED', DOWNLOADS_DISABLED_MESSAGE)
    return {**grant, 'enabled': True, 'directory': 'downloads'}


class PersonalConnector:
    def __init__(self, private_root=None, *, clock=time.time):
        self.private_root = Path(private_root or Path(__file__).resolve().parents[1] / 'data/private/personal_connector')
        # A project checkout may be on an iCloud-synced Desktop. Keep pairing
        # where it is, but never put new history in the checkout by default.
        # Explicit private stores (e.g. isolated SDK tests) stay self-contained.
        self.archive_root = (Path.home() / 'Library/Application Support/SamanthaWhatsApp/Archive'
                             if private_root is None else self.private_root)
        self.import_root = (Path.home() / 'Library/Application Support/SamanthaPersonalConnector/Imports'
                            if private_root is None else self.private_root / 'chatgpt-inbox')
        self.database = self.private_root / 'state.sqlite3'
        self.clock = clock

    @contextmanager
    def _db(self, *, write=False):
        if write:
            self.private_root.mkdir(parents=True, mode=0o700, exist_ok=True)
            if self.private_root.is_symlink() or self.database.is_symlink():
                raise ConnectorError('FORBIDDEN', 'Soukromé úložiště není bezpečné.')
            os.chmod(self.private_root, 0o700)
            # Create with restrictive permissions before SQLite opens it.
            fd = os.open(self.database, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
            os.close(fd)
            os.chmod(self.database, 0o600)
        connection = sqlite3.connect(str(self.database) if write else self.database.as_uri() + '?mode=ro', uri=not write, timeout=5)
        connection.row_factory = sqlite3.Row
        try:
            if write:
                connection.execute('BEGIN IMMEDIATE')
                connection.execute('CREATE TABLE IF NOT EXISTS config (singleton INTEGER PRIMARY KEY CHECK(singleton=1), body TEXT NOT NULL)')
                connection.execute('CREATE TABLE IF NOT EXISTS refs (id TEXT PRIMARY KEY, expires REAL NOT NULL, generation TEXT NOT NULL, body TEXT NOT NULL)')
            yield connection
            if write:
                connection.commit()
        finally:
            connection.close()

    @staticmethod
    def _config(connection):
        row = connection.execute('SELECT body FROM config WHERE singleton=1').fetchone()
        return json.loads(row['body']) if row else {'enabled': False, 'root': None, 'generation': ''}

    def status(self):
        config = {'enabled': False, 'root': None}
        relay = {}
        if self.database.exists():
            with self._db() as connection:
                config = self._config(connection)
                if connection.execute("SELECT 1 FROM sqlite_master WHERE name='pc_relay_state'").fetchone():
                    row=connection.execute('SELECT body FROM pc_relay_state WHERE singleton=1').fetchone()
                    relay=json.loads(row['body']) if row else {}
        connected=bool(config['enabled'] and relay.get('generation')==config.get('generation') and relay.get('last_success',0)>self.clock()-90)
        from app.personal_connector_send import NativeWhatsAppTransport
        transport = NativeWhatsAppTransport(self.private_root)
        sender_ready = transport.available() or transport.available(text_only=True)
        return {'mode': 'local-readonly', 'enabled': config['enabled'],
                'directory_id': 'documents', 'folder': Path(config['root']).name if config['root'] else None,
                'downloads_enabled': bool(config['enabled'] and config.get('downloads')),
                'configured': bool(config['root']), 'macConnected': connected,
                'cloud_connected': connected, 'relay_last_seen':relay.get('last_success'), 'whatsapp_available': bool(config['enabled'] and sender_ready),
                'whatsapp_drafts_available': bool(config['enabled']), 'whatsapp_mode': 'confirmed_native' if sender_ready else 'manual_handoff',
                'automatic_sending': bool(config['enabled'] and config.get('wa_send',{}).get('enabled')),
                'capabilities': (['get_latest_photo','send_whatsapp','list_latest_photos','whatsapp_prepare',
                                  'list_whatsapp_files','whatsapp_status'] +
                                 (['import_chatgpt_file'] if 'chatgpt' in config.get('wa_send', {}).get('directories', {}) else []) +
                                 (['search_whatsapp'] if config.get('wa_search') else []) +
                                 (['search_whatsapp_media', 'preview_whatsapp_media']
                                  if any(g.get('media_nonce') for g in config.get('wa_search', {}).values())
                                  else [])) if config['enabled'] else []}

    def control(self, payload):
        if not isinstance(payload, dict) or set(payload) - {'action', 'root', 'confirmed'} or payload.get('confirmed') is not True:
            raise ConnectorError('CONFIRMATION_REQUIRED', 'Změnu potvrď v místním ovládání konektoru.')
        action = payload.get('action')
        if action not in ('configure', 'enable', 'disable', 'enable_downloads', 'disable_downloads') or ('root' in payload and action != 'configure'):
            raise ConnectorError('INVALID_ARGUMENTS', 'Neplatná místní akce.')
        if action in ('enable_downloads', 'disable_downloads'):
            return self._control_downloads(action == 'enable_downloads')
        if action in {'enable', 'disable'} and not self.database.exists():
            if action == 'enable':
                raise ConnectorError('FORBIDDEN', 'Nejprve vyber povolenou složku.')
            return self.status()
        mapping = None
        if action == 'configure':
            raw = payload.get('root')
            if not isinstance(raw, str) or not raw or len(raw) > 4096 or not Path(raw).is_absolute():
                raise ConnectorError('FORBIDDEN', 'Vyber absolutní cestu jedné složky s fotografiemi.')
            try:
                root = Path(raw).resolve(strict=True)
                if root in {Path('/'), Path.home()} or any(part.startswith('.') for part in root.parts):
                    raise ConnectorError('FORBIDDEN', 'Kořen disku, domov a skryté složky nejsou povolené.')
                if root.parent == Path.home() and root.name.casefold() == 'downloads':
                    raise ConnectorError('FORBIDDEN', 'Pro Stažené soubory použij samostatné místní povolení.')
                mapping = _directory_mapping(root)
            except OSError:
                raise ConnectorError('FORBIDDEN', 'Složku nelze bezpečně otevřít.') from None
        with self._db(write=True) as connection:
            config = self._config(connection)
            if action == 'enable' and not config['root']:
                raise ConnectorError('FORBIDDEN', 'Nejprve vyber povolenou složku.')
            if mapping:
                config.update(mapping)
            if action != 'enable':
                config.pop('downloads', None)
            config.pop('wa_search', None)
            previous = config.pop('wa_send', {})
            # Reset positive grants with the connector, but a block must survive a restart.
            blocked = {cid: entry for cid,entry in previous.get('recipients',{}).items()
                       if entry.get('mode')=='blocked'}
            if blocked:
                config['wa_send'] = {'recipients':blocked,'enabled':False}
            config.update(enabled=action == 'enable', generation=secrets.token_urlsafe(32))
            connection.execute('INSERT OR REPLACE INTO config VALUES (1, ?)', (json.dumps(config),))
        return self.status()

    def _control_downloads(self, allow):
        # A local button grants exactly ~/Downloads. No caller-supplied path,
        # no symlink resolution, and no access to this directory before consent.
        if not self.database.exists():
            raise ConnectorError('FORBIDDEN', 'Nejprve zapni konektor.')
        with self._db(write=True) as connection:
            config = self._config(connection)
            config.get('wa_send', {}).get('directories', {}).pop('downloads', None)
            if allow:
                if not config['enabled']:
                    raise ConnectorError('FORBIDDEN', 'Nejprve zapni konektor.')
                try:
                    grant = _directory_mapping(Path.home() / 'Downloads')
                except OSError:
                    raise ConnectorError('FORBIDDEN', 'Stažené soubory nelze bezpečně otevřít. Ověř přístup na Macu.') from None
                if grant['root_identity'] == config['root_identity']:
                    raise ConnectorError('FORBIDDEN', 'Stažené soubory jsou už nastavené jako hlavní složka.')
                config['downloads'] = {**grant, 'generation': secrets.token_urlsafe(32)}
            else:
                config.pop('downloads', None)
            connection.execute('UPDATE config SET body=? WHERE singleton=1', (json.dumps(config),))
        return self.status()

    @contextmanager
    def _root(self, config):
        if not config['enabled'] or not config['root']:
            raise ConnectorError('FORBIDDEN', 'Konektor je vypnutý nebo nemá povolenou složku.')
        try:
            fd = os.open(config['root'], os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        except OSError:
            raise ConnectorError('FORBIDDEN', 'Povolená složka není dostupná.') from None
        try:
            info = os.fstat(fd)
            device, inode = config['root_identity']
            uuid = config.get('root_volume_uuid')
            # Old mappings remain bound to the saved device and inode. Only a
            # human-confirmed mapping may exchange the device number for a UUID.
            same_volume = _volume_uuid(fd) == uuid if uuid else info.st_dev == device
            if info.st_ino != inode or not same_volume:
                message = DOWNLOADS_CHANGED_MESSAGE if config.get('directory') == 'downloads' else DIRECTORY_CHANGED_MESSAGE
                raise ConnectorError('DIRECTORY_CHANGED', message)
            yield fd
        finally:
            os.close(fd)

    @staticmethod
    @contextmanager
    def _photo_source(root_fd, name):
        from app.personal_connector_files import EXTENSIONS
        if (Path(name).name != name or name.startswith('.') or any(ord(ch)<32 for ch in name)
                or Path(name).suffix.lower() not in set(FORMATS).union(IMPORT_ONLY_FORMATS, *EXTENSIONS.values())):
            raise ConnectorError('FORBIDDEN', 'Nepovolený soubor.')
        try:
            fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=root_fd)
        except OSError:
            raise ConnectorError('FORBIDDEN', 'Fotografii nelze bezpečně otevřít.') from None
        with os.fdopen(fd, 'rb') as source:
            before = os.fstat(source.fileno())
            if not stat.S_ISREG(before.st_mode):
                raise ConnectorError('FORBIDDEN', 'Povoleny jsou jen běžné soubory.')
            if before.st_size > MAX_BYTES:
                raise ConnectorError('RESOURCE_LIMIT', 'Fotografie přesahuje mez 25 MiB.')
            yield source, before

    @staticmethod
    def _materialize(root_fd, name, observed):
        """Only for a new selection. Never refresh an existing reference."""
        with PersonalConnector._photo_source(root_fd, name) as (source, before):
            if not _dataless(before) or identity(before) != identity(observed):
                raise ConnectorError('FILE_CHANGED', 'Fotografie se před stažením změnila.')
            try:
                total, digest, _ = _hash_source(source)
            except OSError:
                raise ConnectorError('CLOUD_UNAVAILABLE', 'Fotografii se nepodařilo stáhnout z cloudu.') from None
            after = os.fstat(source.fileno())
            # First access can change both timestamps. Bind the downloaded bytes
            # to this inode and require a second, fully stable read of the file.
            if (identity(before)[:3] != identity(after)[:3] or total != after.st_size or
                    abs(before.st_mtime_ns - after.st_mtime_ns) >= MATERIALIZATION_MTIME_LIMIT_NS):
                raise ConnectorError('FILE_CHANGED', 'Fotografie se při stahování změnila.')
            if _dataless(after):
                raise ConnectorError('CLOUD_UNAVAILABLE', 'Fotografie stále není stažená na Macu.')
            return after, digest

    @staticmethod
    def _read(root_fd, name, *, include_bytes=False, kind='photo'):
        with PersonalConnector._photo_source(root_fd, name) as (source, before):
            if _dataless(before):
                raise ConnectorError('FILE_CHANGED', 'Fotografie už není dostupná v původním stavu.')
            try:
                if kind != 'photo':
                    from app.personal_connector_files import check
                    check(source, name, kind)
                else:
                    with warnings.catch_warnings():
                        warnings.simplefilter('error', Image.DecompressionBombWarning)
                        image = Image.open(source)
                        if image.format != (FORMATS | IMPORT_ONLY_FORMATS)[Path(name).suffix.lower()]:
                            raise ConnectorError('INVALID_PHOTO', 'Obsah neodpovídá povolené fotografii.')
                        if image.width * image.height > MAX_PIXELS:
                            raise ConnectorError('RESOURCE_LIMIT', 'Fotografie má příliš mnoho pixelů.')
                        image.verify()
                        source.seek(0)
                        decoded = Image.open(source)
                        decoded.load()
                source.seek(0)
                total, digest, payload = _hash_source(source, include_bytes=include_bytes)
            except ConnectorError:
                raise
            except (Image.DecompressionBombError, Image.DecompressionBombWarning):
                raise ConnectorError('RESOURCE_LIMIT', 'Fotografie má příliš mnoho pixelů.') from None
            except (OSError, SyntaxError, ValueError):
                raise ConnectorError('INVALID_PHOTO', 'Soubor není platná podporovaná fotografie.') from None
            after = os.fstat(source.fileno())
            if _dataless(after) or identity(before) != identity(after) or total != after.st_size:
                raise ConnectorError('FILE_CHANGED', 'Fotografie se při čtení změnila.')
            try:
                current = os.stat(name, dir_fd=root_fd, follow_symlinks=False)
            except OSError:
                raise ConnectorError('FILE_CHANGED', 'Fotografie už není ve složce dostupná.') from None
            if _dataless(current) or identity(current) != identity(after):
                raise ConnectorError('FILE_CHANGED', 'Položka ve složce se při čtení změnila.')
            record = {'name': name, 'identity': identity(after), 'sha256': digest}
            if include_bytes:
                record['_bytes'] = payload
            return record

    def list_latest_photos(self, directory_id='documents', limit=3):
        return self.list_files(directory_id, 'photo', limit)

    def list_files(self, directory_id, kind, limit=3, query=''):
        from app.personal_connector_files import EXTENSIONS, grant
        import unicodedata
        if (kind not in ('photo','video','document') or not isinstance(query,str) or len(query)>120
                or any(c in query for c in ('/', '\\', '\0'))):
            raise ConnectorError('INVALID_ARGUMENTS','Neplatný typ nebo název souboru.')
        formats = FORMATS if kind == 'photo' else EXTENSIONS[kind]
        folded_query = unicodedata.normalize('NFC',query).casefold()
        if directory_id not in PHOTO_DIRECTORIES or type(limit) is not int or not 1 <= limit <= 20:
            raise ConnectorError('INVALID_ARGUMENTS', 'Povoleny jsou documents, downloads a limit 1 až 20.')
        if not self.database.exists():
            raise ConnectorError('FORBIDDEN', 'Konektor je vypnutý.')
        # Serializes listings against kill-switch/config changes, including across processes.
        with self._db(write=True) as connection:
            stored = self._config(connection)
            config = _photo_mapping(stored, directory_id)
            if kind != 'photo':
                epoch = grant(stored, directory_id, kind, config['generation'])
            with self._root(config) as fd:
                candidates = []
                with os.scandir(fd) as entries:
                    for count, entry in enumerate(entries, 1):
                        if count > MAX_ENTRIES:
                            raise ConnectorError('RESOURCE_LIMIT', 'Složka má příliš mnoho položek; vyber menší složku.')
                        if (not entry.name.startswith('.') and Path(entry.name).suffix.lower() in formats
                                and folded_query in unicodedata.normalize('NFC',entry.name).casefold()
                                and not any(ord(ch)<32 for ch in entry.name)):
                            if entry.is_file(follow_symlinks=False):
                                info = entry.stat(follow_symlinks=False)
                                candidates.append((-info.st_mtime_ns, entry.name, info, None))
                heapq.heapify(candidates)
                files, rejected, checked = [], 0, 0
                while candidates and len(files) < limit:
                    _, name, observed, downloaded_hash = heapq.heappop(candidates)
                    if downloaded_hash is None:
                        checked += 1
                        if checked > MAX_CANDIDATES:
                            raise ConnectorError('RESOURCE_LIMIT', 'Příliš mnoho kandidátů k ověření.')
                        if _dataless(observed):
                            local, digest = self._materialize(fd, name, observed)
                            # The final mtime can change the order of the selection.
                            heapq.heappush(candidates, (-local.st_mtime_ns, name, local, digest))
                            continue
                    try:
                        record = self._read(fd, name) if kind == 'photo' else self._read(fd, name, kind=kind)
                        if kind != 'photo':
                            record.update(kind=kind, file_grant=epoch)
                    except ConnectorError as exc:
                        if exc.code not in ('INVALID_PHOTO','INVALID_FILE'):
                            raise
                        rejected += 1
                        continue
                    if (record['identity'] != identity(observed) or
                            (downloaded_hash is not None and record['sha256'] != downloaded_hash)):
                        raise ConnectorError('FILE_CHANGED', 'Složka se při výběru změnila; výsledek nebyl potvrzen.')
                    token = secrets.token_urlsafe(32)
                    expires = self.clock() + REFERENCE_TTL
                    connection.execute('DELETE FROM refs WHERE expires <= ?', (self.clock(),))
                    if connection.execute('SELECT count(*) FROM refs').fetchone()[0] >= 1000:
                        raise ConnectorError('RESOURCE_LIMIT', 'Příliš mnoho platných odkazů; počkej na jejich vypršení.')
                    record['directory'] = directory_id
                    connection.execute('INSERT INTO refs VALUES (?, ?, ?, ?)', (token, expires, config['generation'], json.dumps(record)))
                    files.append({'file_id': token, 'name': name, 'size_bytes': record['identity'][2],
                                  'modified_at': record['identity'][3] / 1e9, 'expires_at': expires})
        return {'mode': 'local-readonly', 'directory_id': directory_id, 'files': files, 'count': len(files),
                'rejected_non_photos': rejected, 'recursive': False, 'cloud_connected': False}

    def _verified_reference(self, connection, config, file_id, *, include_bytes=False):
        """Private transaction boundary shared with the WhatsApp draft store."""
        if not isinstance(file_id, str) or not 40 <= len(file_id) <= 64:
            raise ConnectorError('FORBIDDEN', 'Neznámý odkaz na fotografii.')
        row = connection.execute('SELECT * FROM refs WHERE id=?', (file_id,)).fetchone()
        if not row:
            raise ConnectorError('FORBIDDEN', 'Odkaz už není povolený.')
        expected = json.loads(row['body'])
        # References issued before folder selection always belong to Documents.
        directory = expected.pop('directory', 'documents')
        if directory == 'chatgpt':
            from app.personal_connector_import import verify
            return verify(self, connection, config, row, expected, include_bytes)
        mapping = _photo_mapping(config, directory)
        if row['generation'] != mapping['generation']:
            raise ConnectorError('FORBIDDEN', 'Odkaz už není povolený.')
        if row['expires'] <= self.clock():
            raise ConnectorError('EXPIRED', 'Odkaz na fotografii vypršel.')
        kind = expected.get('kind', 'photo')
        with self._root(mapping) as fd:
            if kind == 'photo':
                actual = self._read(fd, expected['name'], include_bytes=True) if include_bytes else self._read(fd, expected['name'])
            else:
                from app.personal_connector_files import grant
                epoch = grant(config, directory, kind, mapping['generation'])
                if expected.get('file_grant') != epoch:
                    raise ConnectorError('FORBIDDEN','Oprávnění přílohy se změnilo.')
                actual = self._read(fd, expected['name'], include_bytes=include_bytes, kind=kind)
                actual.update(kind=kind, file_grant=epoch)
        payload = actual.pop('_bytes', None)
        if actual != expected:
            raise ConnectorError('FILE_CHANGED', 'Fotografie se změnila; připrav nový výběr.')
        if row['expires'] <= self.clock():
            raise ConnectorError('EXPIRED', 'Odkaz na fotografii vypršel během čtení.')
        actual['directory'] = directory
        return actual, row['expires'], payload

    def verify_file(self, file_id):
        """Internal preparation boundary, returns metadata only, never a path/bytes."""
        if not self.database.exists():
            raise ConnectorError('FORBIDDEN', 'Neznámý odkaz na fotografii.')
        with self._db(write=True) as connection:
            config = self._config(connection)
            actual, _, _ = self._verified_reference(connection, config, file_id)
            return {'file_id': file_id, 'verified': True, 'name': actual['name'], 'sha256': actual['sha256']}
