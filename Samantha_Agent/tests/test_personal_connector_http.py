import http.client
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
from types import SimpleNamespace
from urllib.parse import urlparse

from PIL import Image
from app import cockpit
from app.personal_connector import PersonalConnector
from app.cockpit_personal_connector import connector_post_route


class PersonalConnectorHttpTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name).resolve()
        self.photos = self.base / 'photos'
        self.photos.mkdir()
        self.connector = PersonalConnector(self.base / 'private')
        patched = patch('app.cockpit_personal_connector.service', return_value=self.connector)
        patched.start()
        self.addCleanup(patched.stop)
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), cockpit.CockpitServer().make_handler())
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.close)
        self.host = f'127.0.0.1:{self.server.server_port}'

    def close(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def call(self, path, body=None, origin='same'):
        connection = http.client.HTTPConnection('127.0.0.1', self.server.server_port)
        headers = {'Content-Type': 'application/json'}
        if origin is not None:
            headers['Origin'] = 'http://' + self.host if origin == 'same' else origin
        connection.request('GET' if body is None else 'POST', path, body=None if body is None else json.dumps(body), headers=headers)
        response = connection.getresponse()
        result = response.status, dict(response.getheaders()), response.read()
        connection.close()
        return result

    def test_status_and_ui_do_not_create_storage(self):
        code, headers, raw = self.call('/api/personal-connector/status')
        self.assertEqual(code, 200)
        self.assertFalse(json.loads(raw)['enabled'])
        self.assertIn('no-store', headers['Cache-Control'])
        code, headers, raw = self.call('/personal-connector')
        self.assertEqual(code, 200)
        self.assertIn('Vypnout konektor'.encode(), raw)
        self.assertIn(b'textContent', raw)
        self.assertNotIn(b'innerHTML', raw)
        self.assertFalse(self.connector.private_root.exists())

    def test_configure_enable_list_and_kill_switch(self):
        Image.new('RGB', (12, 12)).save(self.photos / 'sample.jpg')
        for action, extra in [('configure', {'root': str(self.photos)}), ('enable', {})]:
            code, _, raw = self.call('/api/personal-connector/control', {'action': action, 'confirmed': True, **extra})
            self.assertEqual(code, 200, raw)
        code, _, raw = self.call('/api/personal-connector/photos', {'directory_id': 'documents', 'limit': 3})
        self.assertEqual(code, 200, raw)
        self.assertEqual(json.loads(raw)['files'][0]['name'], 'sample.jpg')
        self.call('/api/personal-connector/control', {'action': 'disable', 'confirmed': True})
        code, _, raw = self.call('/api/personal-connector/photos', {})
        self.assertEqual(code, 400)
        self.assertEqual(json.loads(raw)['error'], 'FORBIDDEN')

    def test_missing_and_foreign_origin_never_grants_permissions(self):
        for origin in (None, 'https://evil.example'):
            code, _, raw = self.call('/api/personal-connector/control', {'action': 'configure', 'confirmed': True, 'root': str(self.photos)}, origin)
            self.assertEqual(code, 403, raw)
        self.assertFalse(self.connector.private_root.exists())

    def test_forwarded_header_and_remote_peer_cannot_configure(self):
        # Direct route boundary test complements the real HTTP loopback checks.
        sent = []
        handler = SimpleNamespace(client_address=('192.0.2.5', 123), headers={'Host': 'localhost:8765', 'Origin': 'http://localhost:8765', 'X-Forwarded-For': '127.0.0.1'})
        with patch('app.cockpit_personal_connector._send', side_effect=lambda *a, **k: sent.append((a, k))):
            connector_post_route(urlparse('/api/personal-connector/control'), handler, connector=self.connector)
        self.assertEqual(sent[0][0][2], 403)
        self.assertFalse(self.connector.private_root.exists())

    def test_strict_payload_no_path_read_or_shell(self):
        for payload in ({'path': '/etc/passwd'}, {'directory_id': 'documents', 'shell': 'ls'}, {'limit': True}):
            code, _, raw = self.call('/api/personal-connector/photos', payload)
            self.assertEqual(code, 400, raw)
        code, _, raw = self.call('/api/personal-connector/control', {'action': 'configure', 'root': str(self.photos)})
        self.assertEqual(code, 400)
        self.assertFalse(self.connector.private_root.exists())

    def test_query_is_rejected(self):
        code, _, _ = self.call('/api/personal-connector/control?root=/etc', {'action': 'disable', 'confirmed': True})
        self.assertEqual(code, 400)
        self.assertFalse(self.connector.private_root.exists())
