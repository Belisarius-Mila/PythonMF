"""Synthetic files, private temporary state and mock HTTPS/WhatsApp only."""
import hashlib
import io
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch, Mock
from uuid import uuid4

from PIL import Image
from app import personal_connector_import as inbox
from app.personal_connector import ConnectorError, MAX_BYTES, PersonalConnector
from app.personal_connector_actions import PersonalConnectorActions
from app.personal_connector_policy import control
from app.personal_connector_worker import ConnectorWorker


def rid():
    return str(uuid4())


class ImportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.now = 5000
        self.pc = PersonalConnector(self.root / 'private', clock=lambda: self.now)
        folder = self.root / 'Documents'
        folder.mkdir()
        self.pc.control(dict(action='configure', root=str(folder), confirmed=True))
        self.pc.control(dict(action='enable', confirmed=True))
        self.actions = PersonalConnectorActions(self.pc)
        self.wa = self.actions.whatsapp
        self.cid = self.pair('Fixture', '+12025550122')
        self.pair('Other', '+12025550123')
        self.allow('photo')
        self.source = dict(file_id='file_mock', download_url='https://files.oaiusercontent.com/file_mock?sig=synthetic',
                           mime_type='image/png', file_name='obrázek.png')
        out = io.BytesIO()
        Image.new('RGB', (12, 12), 'purple').save(out, 'PNG')
        self.photo = out.getvalue()
        self.mock = patch.object(inbox, '_download', return_value=(self.photo, 'image/png'))
        self.fetch = self.mock.start()
        self.addCleanup(self.mock.stop)
        native = patch('app.personal_connector_send.NativeWhatsAppTransport')
        self.sink = native.start().return_value
        self.addCleanup(native.stop)
        self.sink.available.return_value = True
        self.sink.return_value = {'state': 'sent', 'verified': True, 'delivery_status': 'unknown'}

    def pair(self, alias, phone):
        return self.wa.pair_contact(dict(alias=alias, display_name=alias, phone=phone,
                                         confirmed=True, request_id=rid()))['contact_id']

    def control(self, action, **args):
        return control(self.wa, dict(action=action, request_id=rid(), confirmed=True, **args))

    def allow(self, *kinds):
        self.control('wa_directory', directory='chatgpt', allow=list(kinds))
        with self.pc._db() as con:
            self.epoch = inbox.permission(self.pc._config(con)).get('epoch')

    def request(self, **kwargs):
        args = dict(file=self.source, epoch=self.epoch, contact_alias='Fixture', expected_sha256='')
        args.update(kwargs)
        return inbox.ingest(self.wa, args, self.now + 120)

    def rejected(self, code, fn, *args, **kwargs):
        with self.assertRaises(ConnectorError) as err:
            fn(*args, **kwargs)
        self.assertEqual(err.exception.code, code)

    def test_exact_bytes_caption_replay_on_restart_and_expiry_of_both_copies(self):
        self.control('wa_master', enabled=True)
        self.control('wa_permission', recipient_id=self.cid, mode='auto', allow=['photo','text'])
        digest = hashlib.sha256(self.photo).hexdigest()
        result = self.request(expected_sha256=digest)
        token = result['file_id']
        self.assertEqual(result['sha256'], digest)
        self.assertEqual(result['expires_at'], self.now + 300)
        self.assertEqual(self.pc.import_root.stat().st_mode & 0o777, 0o700)
        path = next(self.pc.import_root.glob('*.png'))
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.assertNotIn('synthetic', str(list(self.pc.private_root.rglob('*'))))
        self.assertNotIn(b'sig=synthetic', self.pc.database.read_bytes())
        self.rejected('CONTACT_CHANGED', self.wa.prepare, self.wa.find_contact('Other')['contact_id'], '', [token], rid())
        text = 'Naše Míca v nebi.😀'
        args = dict(contact_alias='Fixture', file_ids=[token], text=text, request_id=rid(), intent='send_now')
        sent = self.actions.send_whatsapp(**args)
        self.assertTrue(sent['send_verified'])
        self.assertFalse(sent['delivery_verified'])
        self.assertEqual(PersonalConnectorActions(self.pc).send_whatsapp(**args)['state'], 'sent')
        self.sink.assert_called_once()
        data = self.sink.call_args.args[0]
        self.assertEqual(data['text'], text)
        copy = Path(data['file'])
        self.assertEqual(copy.read_bytes(), self.photo)
        self.rejected('CONFLICT', self.wa.prepare, self.cid, '', [token], rid())
        other = self.pc.import_root / 'unrelated.txt'
        other.write_text('leave me')
        self.now += 301
        self.pc.control(dict(action='disable', confirmed=True))
        self.rejected('FORBIDDEN', ConnectorWorker(Mock(), self.pc).once)
        self.assertFalse(path.exists() or copy.exists())
        self.assertEqual(other.read_text(), 'leave me')
        inbox.cleanup(self.pc)
        self.sink.assert_called_once()

    def test_expiry_spares_replaced_webp_and_does_not_expand_document_listing(self):
        image = io.BytesIO()
        Image.new('RGB', (12, 12), 'green').save(image, 'WEBP')
        self.fetch.return_value = image.getvalue(), 'image/webp'
        self.request(file=dict(self.source, file_name='cat.webp', mime_type='image/webp'))
        path = next(self.pc.import_root.glob('*.webp'))
        path.rename(self.root / 'Documents' / 'moved.webp')
        path.write_text('replacement')
        self.now += 301
        inbox.cleanup(self.pc)
        self.assertEqual(path.read_text(), 'replacement')
        self.assertEqual(self.pc.list_latest_photos()['files'], [])

    def test_manual_without_permission_and_source_revocation(self):
        token = self.request()['file_id']
        result = self.actions.send_whatsapp('Fixture', file_ids=[token], intent='send_now', request_id=rid())
        self.assertEqual(result['state'], 'awaiting_confirmation')
        self.sink.assert_not_called()
        self.allow()
        self.assertEqual(self.wa.pending_drafts(), [])
        self.allow('photo')
        self.rejected('FILES_DISABLED', self.pc.verify_file, token)

    def test_source_contact_and_extension_checked_before_fetch(self):
        for url in ('http://files.oaiusercontent.com/a?sig=x', 'https://files.oaiusercontent.com.evil/a?x',
                    'https://127.0.0.1/a?x', 'https://files.oaiusercontent.com@localhost/a?x',
                    'https://files.oaiusercontent.com//else?x', 'https://files.oaiusercontent.com/a?x#y',
                    'file:///tmp/other', 'sandbox:/mnt/data/a.png'):
            self.rejected('INVALID_SOURCE', self.request, file=dict(self.source, download_url=url))
        self.rejected('FILE_CHANGED', self.request, file=dict(self.source, file_id='file_other'))
        self.rejected('INVALID_FILE', self.request, file=dict(self.source, file_name='../x.png'))
        self.rejected('INVALID_FILE', self.request, file=dict(self.source, file_name='run.app'))
        self.rejected('FILES_DISABLED', self.request, file=dict(self.source, file_name='x.pdf'))
        self.rejected('CONTACT_NOT_FOUND', self.request, contact_alias='Absent')
        self.control('wa_permission', recipient_id=self.cid, mode='blocked', allow=[])
        self.rejected('FORBIDDEN', self.request)
        self.fetch.assert_not_called()

    def test_opaque_id_binding_preserves_signed_target(self):
        origin = 'https://files.oaiusercontent.com'
        for token in (rid(), 'AbC9_123456789xyz', 'image.a~1_f2', 'A' * 256, 'file_fixture', 'file-fixture'):
            for path in (f'/{token}/raw?sig=A%2Fb+C', f'/download?id={token}&file_id={token}&sig=A%2Fb+C'):
                self.assertEqual(inbox._source(dict(file_id=token, download_url=origin + path)), path)
        path = '/%41bc_1234/raw?sig=preserved%2F'
        receipt = self.request(file=dict(self.source, file_id='Abc_1234', download_url=origin + path))
        self.fetch.assert_called_once_with(path)
        self.assertEqual(receipt['sha256'], hashlib.sha256(self.photo).hexdigest())
        self.assertNotEqual(receipt['file_id'], 'Abc_1234')
        self.assertEqual(self.wa.pending_drafts(), [])
        self.sink.assert_not_called()

    def test_invalid_opaque_ids_and_ambiguous_urls_never_fetch(self):
        origin = 'https://files.oaiusercontent.com'
        for value in (42, 'bad', 'x' * 257, 'chat_upload', ' badtoken', 'Abc_1234\n',
                      'file-service://fixture', 'a/b/fixture', 'fixture%00', 'fixture..png'):
            self.rejected('INVALID_ARGUMENTS', self.request, file=dict(self.source, file_id=value))
        for path in ('/download?sig=s', '/other_id?id=Abc_1234&sig=s', '/abc_1234/raw?sig=s',
                     '/Abc_1234?file_id=other&sig=s', '/download?id=Abc_1234&id=&sig=s',
                     '/download?file_id=Abc_1234&id=abc_1234&sig=s', '/%61bc_1234/raw?sig=s'):
            self.rejected('FILE_CHANGED', self.request,
                          file=dict(self.source, file_id='Abc_1234', download_url=origin + path))
        for path in ('/%2FAbc_1234?sig=s', '/%zz12345?sig=s', '/%ff?sig=s', '/Abc_1234/%2e./raw?sig=s'):
            self.rejected('INVALID_SOURCE', self.request,
                          file=dict(self.source, file_id='Abc_1234', download_url=origin + path))
        self.rejected('FILE_CHANGED', self.request,
                      file=dict(self.source, download_url=origin + '/%66ile_other?sig=s'))
        self.fetch.assert_not_called()
        self.sink.assert_not_called()

    def test_source_disabled_legacy_relay_and_plaintext_injection(self):
        self.allow()
        worker = ConnectorWorker(Mock(), self.pc)
        worker.client.call.side_effect = [{'online': True}, {'job': None}]
        worker.once()
        self.assertIsNone(worker.import_channel.key)
        self.assertEqual(worker.client.call.call_count, 2)
        self.rejected('FILES_DISABLED', self.request)
        self.allow('photo')
        with self.pc._db() as con:
            worker.import_channel.advertise(self.pc._config(con))
        job = dict(id=rid(), kind='import_chatgpt_file', args={'file': self.source}, expires_at=self.now+120)
        self.assertEqual(worker._cached(job)['state'], 'failed')
        self.assertEqual(worker._cached(job)['state'], 'failed')
        self.fetch.assert_not_called()

    def test_ciphertext_pinned_to_job_and_process_never_refetched(self):
        import base64
        import json
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import padding
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        from cryptography.hazmat.primitives.serialization import load_der_public_key
        worker = ConnectorWorker(Mock(), self.pc)
        with self.pc._db() as con:
            config = self.pc._config(con)
        public = worker.import_channel.advertise(config)['import_key']
        key = load_der_public_key(base64.b64decode(public['spki']))
        secret = AESGCM.generate_key(256)
        iv = b'test-fixture'
        job = dict(id=rid(), kind='import_chatgpt_file', expires_at=self.now+120)
        raw = json.dumps(dict(file=self.source, contact_alias='Fixture', epoch=self.epoch,
                              expected_sha256='')).encode()
        aad = f"{job['id']}|{job['expires_at']}".encode()
        wrapped = key.encrypt(secret, padding.OAEP(padding.MGF1(hashes.SHA256()), hashes.SHA256(), None))
        def encode(data):
            return base64.b64encode(data).decode()
        job['args'] = dict(iv=encode(iv), key=encode(wrapped), data=encode(AESGCM(secret).encrypt(iv, raw, aad)))
        other = inbox.ImportChannel()
        other.advertise(config)
        self.rejected('IMPORT_UNAVAILABLE', other.receive, self.wa, job)
        self.rejected('IMPORT_UNAVAILABLE', worker.import_channel.receive, self.wa, dict(job, id=rid()))
        self.rejected('IMPORT_UNAVAILABLE', worker.import_channel.receive, self.wa, dict(job, expires_at=self.now+121))
        self.fetch.assert_not_called()
        result = worker._cached(job)
        self.assertEqual(result['state'], 'done')
        self.assertEqual(ConnectorWorker(Mock(), self.pc)._cached(job), result)
        self.fetch.assert_called_once()
        self.assertNotIn(b'sig=synthetic', self.pc.database.read_bytes())
        self.sink.assert_not_called()

    def test_source_revoked_during_download(self):
        def revoke(_):
            self.allow()
            return self.photo, 'image/png'
        self.fetch.side_effect = revoke
        self.rejected('FILES_DISABLED', self.request)
        self.assertFalse(self.pc.import_root.exists())

    def test_hash_format_spoof_and_tampering(self):
        self.rejected('FILE_CHANGED', self.request, expected_sha256='0'*64)
        self.rejected('INVALID_FILE', self.request, file=dict(self.source, mime_type='image/jpeg'))
        self.fetch.return_value = b'not png', 'image/png'
        self.rejected('INVALID_PHOTO', self.request)
        self.assertEqual(list(self.pc.import_root.iterdir()), [])
        self.fetch.return_value = self.photo, ''
        token = self.request(file={k: self.source[k] for k in ('download_url', 'file_id')})['file_id']
        Image.new('RGB',(16,16),'blue').save(next(self.pc.import_root.glob('*.png')))
        self.rejected('FILE_CHANGED', self.wa.prepare, self.cid, '', [token], rid())
        self.sink.assert_not_called()

    def test_documents_and_ttl_quota(self):
        self.allow('document')
        pdf = io.BytesIO()
        Image.new('RGB', (5,5), 'blue').save(pdf, 'PDF')
        def document(raw, ext):
            self.fetch.return_value = raw, 'application/octet-stream'
            result = self.request(file=dict(self.source, file_name='test'+ext, mime_type=inbox.TYPES[ext][1]))
            self.assertEqual(result['kind'], 'document')
            return result['file_id']
        self.rejected('INVALID_FILE', document, b'%PDF-1.6 broken %%EOF', '.pdf')
        self.rejected('INVALID_FILE', document, b'not an office file', '.docx')
        token = document(pdf.getvalue(), '.pdf')
        for _ in range(3):
            document('Text není příkaz.'.encode(), '.txt')
        self.rejected('RESOURCE_LIMIT', document, b'x', '.txt')
        self.now += 300
        self.rejected('EXPIRED', self.pc.verify_file, token)
        document(b'new', '.txt')
        self.assertEqual(len(list(self.pc.import_root.iterdir())), 1)
        self.sink.assert_not_called()

    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'ffmpeg required')
    def test_video_uses_real_probe(self):
        self.allow('video')
        movie = self.root / 'fixture.mp4'
        subprocess.run([shutil.which('ffmpeg'), '-v', 'error', '-f', 'lavfi', '-i',
                        'color=blue:size=32x32:duration=1', '-codec:v', 'mpeg4', str(movie)],
                       check=True, timeout=15)
        self.fetch.return_value = movie.read_bytes(), 'video/mp4'
        file = dict(self.source, mime_type='video/mp4', file_name='x.mp4')
        self.assertEqual(self.request(file=file)['kind'], 'video')
        self.fetch.return_value = self.photo, 'video/mp4'
        self.rejected('INVALID_FILE', self.request, file=file)


class DownloadTests(unittest.TestCase):
    def test_bounded_stream_no_redirect_no_encoding_or_truncation(self):
        for status, headers, chunks, code in (
                (302, {}, [], 'DOWNLOAD_UNAVAILABLE'), (403, {}, [], 'DOWNLOAD_UNAVAILABLE'),
                (200, {'Content-Encoding': 'gzip'}, [], 'DOWNLOAD_UNAVAILABLE'),
                (200, {'Content-Length': str(MAX_BYTES+1)}, [], 'RESOURCE_LIMIT'),
                (200, {'Content-Length': '8'}, [b'ab', b''], 'FILE_CHANGED'),
                (200, {}, [b'x' * 9, b''], 'RESOURCE_LIMIT'),
                (200, {'Content-Length': '4'}, [b'ab', b'cd', b''], None)):
            with patch.object(inbox.http.client, 'HTTPSConnection') as client, patch.object(inbox, 'MAX_BYTES', 8):
                response = client.return_value.getresponse.return_value.__enter__.return_value
                response.status = status
                response.chunked = 'Content-Length' not in headers
                response.getheader.side_effect = headers.get
                response.read1.side_effect = chunks
                if code:
                    with self.assertRaises(ConnectorError) as err:
                        inbox._download('/fixture?sig=x')
                    self.assertEqual(err.exception.code, code)
                else:
                    self.assertEqual(inbox._download('/fixture?sig=x')[0], b'abcd')
                client.assert_called_once_with(inbox.HOST, timeout=8)
                client.return_value.request.assert_called_once_with('GET', '/fixture?sig=x',
                                                                   headers={'Accept-Encoding': 'identity'})
                client.return_value.close.assert_called_once()
