import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image
from app.personal_connector import ConnectorError, PersonalConnector


class PersonalConnectorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name).resolve()
        self.photos = self.base / 'photos'
        self.photos.mkdir()
        self.now = 1000
        self.service = PersonalConnector(self.base / 'private', clock=lambda: self.now)

    def configure(self, enabled=True):
        self.service.control({'action': 'configure', 'root': str(self.photos), 'confirmed': True})
        if enabled:
            self.service.control({'action': 'enable', 'confirmed': True})

    def photo(self, name='test.jpg', modified=100, fmt=None):
        path = self.photos / name
        Image.new('RGB', (12, 12), 'red').save(path, format=fmt)
        os.utime(path, ns=(modified, modified))
        return path

    def assertCode(self, code, operation):
        with self.assertRaises(ConnectorError) as caught:
            operation()
        self.assertEqual(caught.exception.code, code)

    def test_default_off_and_status_creates_nothing(self):
        self.assertFalse(self.service.status()['enabled'])
        self.assertFalse(self.service.status()['macConnected'])
        self.assertFalse(self.service.private_root.exists())
        self.assertCode('FORBIDDEN', self.service.list_latest_photos)
        self.assertFalse(self.service.private_root.exists())

    def test_mapping_is_explicit_and_does_not_enable(self):
        self.configure(enabled=False)
        self.assertFalse(self.service.status()['enabled'])
        self.assertCode('FORBIDDEN', self.service.list_latest_photos)
        self.assertEqual(self.service.status()['folder'], 'photos')
        self.assertEqual(self.service.database.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.service.private_root.stat().st_mode & 0o777, 0o700)

    def test_latest_three_and_name_ties_without_source_changes(self):
        for name, date in [('b.jpg', 10), ('a.jpg', 10), ('c.png', 20), ('d.jpg', 1)]:
            self.photo(name, date)
        (self.photos / 'note.txt').write_text('not a photo')
        before = {p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.photos.iterdir()}
        self.configure()
        result = self.service.list_latest_photos()
        self.assertEqual([x['name'] for x in result['files']], ['c.png', 'a.jpg', 'b.jpg'])
        self.assertEqual(before, {p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.photos.iterdir()})
        self.assertNotIn(str(self.photos), json.dumps(result))
        self.assertTrue(self.service.verify_file(result['files'][0]['file_id'])['verified'])

    def test_empty_and_fewer_photos(self):
        self.configure()
        self.assertEqual(self.service.list_latest_photos()['count'], 0)
        self.photo()
        self.assertEqual(self.service.list_latest_photos()['count'], 1)

    def test_real_heic_is_supported(self):
        self.photo('test.heic', fmt='HEIF')
        self.configure()
        self.assertEqual(self.service.list_latest_photos()['count'], 1)

    def test_mislabeled_invalid_and_truncated_files_are_rejected(self):
        (self.photos / 'invalid.jpg').write_bytes(b'password not photo')
        self.photo('wrong.jpg', fmt='PNG')
        truncated = self.photo('truncated.jpg')
        truncated.write_bytes(truncated.read_bytes()[:50])
        self.configure()
        self.assertEqual(self.service.list_latest_photos()['count'], 0)
        self.assertEqual(self.service.list_latest_photos()['rejected_non_photos'], 3)

    def test_no_symlinks_subdirectories_hidden_files_or_fifo(self):
        self.photo('.hidden.jpg')
        self.photo('normal.jpg')
        (self.photos / 'nested').mkdir()
        Image.new('RGB', (2, 2)).save(self.photos / 'nested' / 'nested.jpg')
        (self.photos / 'link.jpg').symlink_to(self.photos / 'normal.jpg')
        (self.photos / 'outside.jpg').symlink_to('/etc/passwd')
        os.mkfifo(self.photos / 'pipe.jpg')
        self.configure()
        self.assertEqual([x['name'] for x in self.service.list_latest_photos()['files']], ['normal.jpg'])

    def test_strict_arguments_and_no_arbitrary_paths(self):
        for directory in ('/etc', '../documents', 'documents/x', None):
            self.assertCode('INVALID_ARGUMENTS', lambda: self.service.list_latest_photos(directory))
        for limit in (True, False, 0, 21, 1.5, '3', None):
            self.assertCode('INVALID_ARGUMENTS', lambda: self.service.list_latest_photos(limit=limit))
        for payload in ({'action': 'enable'}, {'action': 'enable', 'confirmed': 'true'}, {'action': 'enable', 'confirmed': True, 'shell': 'ls'}):
            self.assertCode('CONFIRMATION_REQUIRED', lambda: self.service.control(payload))
        self.assertCode('FORBIDDEN', lambda: self.service.control({'action': 'configure', 'root': '/', 'confirmed': True}))
        self.assertCode('FORBIDDEN', lambda: self.service.control({'action': 'enable', 'confirmed': True}))
        self.assertFalse(self.service.private_root.exists())
        self.assertFalse(self.service.status()['enabled'])
        self.service.control({'action': 'disable', 'confirmed': True})
        self.assertFalse(self.service.private_root.exists())

    def test_expiry_survives_reopen(self):
        self.photo()
        self.configure()
        token = self.service.list_latest_photos()['files'][0]['file_id']
        self.now += 301
        reopened = PersonalConnector(self.service.private_root, clock=lambda: self.now)
        self.assertCode('EXPIRED', lambda: reopened.verify_file(token))
        self.assertCode('FORBIDDEN', lambda: reopened.verify_file('x' * 43))

    def test_file_change_requires_new_selection(self):
        path = self.photo()
        self.configure()
        token = self.service.list_latest_photos()['files'][0]['file_id']
        Image.new('RGB', (12, 12), 'blue').save(path)
        self.assertCode('FILE_CHANGED', lambda: self.service.verify_file(token))

    def test_kill_switch_revokes_old_references_even_after_reenable(self):
        self.photo()
        self.configure()
        token = self.service.list_latest_photos()['files'][0]['file_id']
        self.service.control({'action': 'disable', 'confirmed': True})
        self.service.control({'action': 'enable', 'confirmed': True})
        self.assertCode('FORBIDDEN', lambda: self.service.verify_file(token))

    def test_changed_root_is_refused(self):
        self.configure()
        self.photos.rename(self.base / 'old')
        self.photos.mkdir()
        self.assertCode('DIRECTORY_CHANGED', self.service.list_latest_photos)

    def test_volume_uuid_keeps_the_same_root_authorized_after_device_renumbering(self):
        self.photo()
        with patch('app.personal_connector._volume_uuid', return_value='a' * 32):
            self.configure()
            with self.service._db(write=True) as db:
                config = self.service._config(db)
                self.assertEqual(config['root_volume_uuid'], 'a' * 32)
                config['root_identity'][0] += 1
                db.execute('UPDATE config SET body=?', (json.dumps(config),))
            self.assertEqual(self.service.list_latest_photos()['count'], 1)

    def test_legacy_mapping_refuses_device_renumbering_until_explicit_reconfirmation(self):
        with patch('app.personal_connector._volume_uuid', return_value=None):
            self.configure()
        with self.service._db(write=True) as db:
            config = self.service._config(db)
            del config['root_volume_uuid']
            db.execute('UPDATE config SET body=?', (json.dumps(config),))
        self.assertEqual(self.service.list_latest_photos()['count'], 0)
        with self.service._db(write=True) as db:
            config['root_identity'][0] += 1
            db.execute('UPDATE config SET body=?', (json.dumps(config),))
        with patch('app.personal_connector._volume_uuid', return_value='a' * 32):
            self.assertCode('DIRECTORY_CHANGED', self.service.list_latest_photos)
            self.configure()
            self.assertEqual(self.service.list_latest_photos()['count'], 0)

    def test_pinned_volume_uuid_must_match_even_if_device_and_inode_match(self):
        with patch('app.personal_connector._volume_uuid', return_value='a' * 32):
            self.configure()
        for volume in ('b' * 32, None):
            with self.subTest(volume=volume), patch('app.personal_connector._volume_uuid', return_value=volume):
                self.assertCode('DIRECTORY_CHANGED', self.service.list_latest_photos)

    def test_file_race_between_enumeration_and_read_is_refused(self):
        path = self.photo()
        self.configure()
        original = self.service._read
        def changed(fd, name):
            Image.new('RGB', (24, 24), 'blue').save(path)
            return original(fd, name)
        with patch.object(self.service, '_read', side_effect=changed):
            self.assertCode('FILE_CHANGED', self.service.list_latest_photos)

    def test_replaced_leaf_symlink_is_refused(self):
        path = self.photo()
        self.configure()
        original = self.service._read
        def changed(fd, name):
            path.rename(self.base / 'original.jpg')
            path.symlink_to(self.base / 'original.jpg')
            return original(fd, name)
        with patch.object(self.service, '_read', side_effect=changed):
            self.assertCode('FORBIDDEN', self.service.list_latest_photos)

    def test_scan_and_size_limits_are_explicit_errors(self):
        path = self.photo()
        self.configure()
        with patch('app.personal_connector.MAX_ENTRIES', 0):
            self.assertCode('RESOURCE_LIMIT', self.service.list_latest_photos)
        with patch('app.personal_connector.MAX_BYTES', path.stat().st_size - 1):
            self.assertCode('RESOURCE_LIMIT', self.service.list_latest_photos)
        with patch('app.personal_connector.MAX_PIXELS', 1):
            self.assertCode('RESOURCE_LIMIT', self.service.list_latest_photos)

    def test_sdk_has_only_two_read_tools_and_no_permission_control(self):
        from app.personal_connector_tools import personal_connector_status, personal_connector_latest_photos
        self.assertEqual(personal_connector_status.name, 'personal_connector_status')
        schema = personal_connector_latest_photos.params_json_schema
        self.assertEqual(set(schema['properties']), {'directory_id', 'limit'})
        self.assertFalse(schema['additionalProperties'])
        from app.samantha_agent import build_agent
        with patch('app.samantha_agent.format_runtime_capability_policy', return_value='synthetic policy'):
            agent = build_agent('synthetic test memory')
        names = {tool.name for tool in agent.tools}
        self.assertIn('personal_connector_status', names)
        self.assertIn('personal_connector_latest_photos', names)
        self.assertFalse(any('connector_control' in name for name in names))
