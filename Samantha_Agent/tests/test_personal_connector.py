from contextlib import contextmanager
import json
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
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

    def downloads(self):
        self.configure()
        self.enterContext(patch.object(Path, 'home', return_value=self.base))
        folder = self.base / 'Downloads'
        folder.mkdir()
        return folder

    def test_downloads_need_local_permission_and_never_fall_back(self):
        from app.personal_connector_actions import PersonalConnectorActions
        self.photo()
        folder = self.downloads()
        actions = PersonalConnectorActions(self.service)
        request = {'directory':'downloads', 'include_preview':False}
        self.assertFalse(self.service.status()['downloads_enabled'])
        self.assertCode('DOWNLOADS_DISABLED', lambda: actions.execute('get_latest_photo', request))
        self.assertCode('CONFIRMATION_REQUIRED', lambda: self.service.control({'action':'enable_downloads'}))
        self.assertCode('INVALID_ARGUMENTS', lambda: self.service.control(
            {'action':'enable_downloads', 'confirmed':True, 'root':str(folder)}))
        self.assertCode('FORBIDDEN', lambda: self.service.control(
            {'action':'configure', 'confirmed':True, 'root':str(folder)}))
        self.service.control({'action':'enable_downloads', 'confirmed':True})
        (folder / 'nested').mkdir()
        Image.new('RGB',(6,6)).save(folder / 'nested' / 'nested.jpg')
        (folder / 'link.jpg').symlink_to(self.photos / 'test.jpg')
        self.assertEqual(actions.execute('get_latest_photo', request)['state'], 'empty')
        self.assertEqual(actions.execute('get_latest_photo', {'include_preview':False})['directory'], 'documents')
        for value in (None, '', ['downloads'], 'Downloads', '../downloads', '/tmp', 'downloads/a'):
            self.assertCode('INVALID_ARGUMENTS', lambda: actions.execute('get_latest_photo', dict(request, directory=value)))
        self.assertCode('INVALID_ARGUMENTS', lambda: actions.execute('get_latest_photo', dict(request, root='/tmp')))

    def test_download_refs_bound_to_folder_even_after_revocation_and_regrant(self):
        import hashlib
        from app.personal_connector_actions import PersonalConnectorActions
        doc = self.photo()
        folder = self.downloads()
        file = folder / doc.name
        Image.new('RGB',(12,12),'blue').save(file)
        original = self.service.list_latest_photos()['files'][0]['file_id']
        self.service.control({'action':'enable_downloads','confirmed':True})
        result = PersonalConnectorActions(self.service).get_latest_photo(True, 'downloads')
        self.assertEqual(result['directory'], 'downloads')
        self.assertIn('preview', result)
        self.assertNotIn(str(folder), json.dumps(result))
        token = result['photo']['file_id']
        self.assertEqual(self.service.verify_file(token)['sha256'], hashlib.sha256(file.read_bytes()).hexdigest())
        self.service.control({'action':'disable_downloads','confirmed':True})
        self.assertCode('DOWNLOADS_DISABLED', lambda: self.service.verify_file(token))
        self.service.control({'action':'enable_downloads','confirmed':True})
        self.assertCode('FORBIDDEN', lambda: self.service.verify_file(token))
        self.assertEqual(self.service.verify_file(original)['sha256'], hashlib.sha256(doc.read_bytes()).hexdigest())
        for action in ('disable', 'enable'):
            self.service.control({'action':action, 'confirmed':True})
        self.assertFalse(self.service.status()['downloads_enabled'])

    def test_downloads_refuse_symlink_and_replaced_directory(self):
        folder = self.downloads()
        grant = {'action':'enable_downloads','confirmed':True}
        self.service.control(grant)
        folder.rename(self.base / 'previous')
        folder.mkdir()
        self.assertCode('DIRECTORY_CHANGED', lambda: self.service.list_latest_photos('downloads'))
        folder.rename(self.base / 'replacement')
        folder.symlink_to(self.base / 'previous', target_is_directory=True)
        self.assertCode('FORBIDDEN', lambda: self.service.control(grant))
        self.assertCode('FORBIDDEN', lambda: self.service.list_latest_photos('downloads'))

    def test_legacy_references_without_directory_are_documents(self):
        self.photo()
        self.configure()
        token = self.service.list_latest_photos()['files'][0]['file_id']
        with self.service._db(write=True) as db:
            record = json.loads(db.execute('SELECT body FROM refs WHERE id=?',(token,)).fetchone()[0])
            record.pop('directory')
            db.execute('UPDATE refs SET body=? WHERE id=?',(json.dumps(record),token))
        self.assertTrue(self.service.verify_file(token)['verified'])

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

    def cloud_photo(self, path, *, new_mtime=200, keep_dataless=False, after_changes=None):
        """Simulate Darwin's first-read transition on one inode, without iCloud."""
        target = path.stat()
        original_fstat = os.fstat
        original_scandir = os.scandir
        calls = []

        def metadata(s, dataless):
            return SimpleNamespace(st_mode=s.st_mode, st_dev=s.st_dev, st_ino=s.st_ino,
                                   st_size=s.st_size, st_mtime_ns=s.st_mtime_ns,
                                   st_ctime_ns=s.st_ctime_ns, st_flags=0x40000000 if dataless else 0)

        def fstat(fd):
            s = original_fstat(fd)
            if s.st_ino != target.st_ino:
                return s
            calls.append(fd)
            if len(calls) == 2:
                os.utime(path, ns=(new_mtime, new_mtime))
                s = original_fstat(fd)
            info = metadata(s, len(calls) == 1 or keep_dataless)
            if len(calls) == 2 and after_changes:
                vars(info).update(after_changes)
            return info

        @contextmanager
        def scandir(fd):
            with original_scandir(fd) as entries:
                yield (SimpleNamespace(name=e.name, is_file=e.is_file,
                                       stat=lambda **kw: metadata(target, True))
                       if e.name == path.name else e for e in entries)

        self.enterContext(patch('app.personal_connector.os.scandir', scandir))
        self.enterContext(patch('app.personal_connector.os.fstat', fstat))
        self.enterContext(patch('app.personal_connector.SF_DATALESS', 0x40000000))
        return calls

    def test_cloud_download_then_stable_read_and_reference(self):
        path = self.photo('cloud.png')
        self.configure()
        calls = self.cloud_photo(path)
        item = self.service.list_latest_photos(limit=1)['files'][0]
        self.assertEqual(len(calls), 4)
        self.assertEqual(item['modified_at'], path.stat().st_mtime_ns / 1e9)
        self.assertTrue(self.service.verify_file(item['file_id'])['verified'])
        os.utime(path, ns=(999, 999))
        self.assertCode('FILE_CHANGED', lambda: self.service.verify_file(item['file_id']))

    def test_cloud_download_reorders_by_final_time_without_duplicate(self):
        path = self.photo('cloud.png', modified=300)
        self.photo('local.jpg', modified=250)
        self.configure()
        self.cloud_photo(path)
        result = self.service.list_latest_photos(limit=2)
        self.assertEqual([item['name'] for item in result['files']], ['local.jpg', 'cloud.png'])

    def test_cloud_download_changed_inode_fails_without_issuing_reference(self):
        path = self.photo()
        self.configure()
        self.cloud_photo(path, after_changes={'st_ino': path.stat().st_ino + 1})
        self.assertCode('FILE_CHANGED', self.service.list_latest_photos)
        with self.service._db() as db:
            self.assertEqual(db.execute('SELECT count(*) FROM refs').fetchone()[0], 0)

    def test_cloud_download_rejects_size_change(self):
        path = self.photo()
        self.configure()
        self.cloud_photo(path, after_changes={'st_size': path.stat().st_size + 1})
        self.assertCode('FILE_CHANGED', self.service.list_latest_photos)

    def test_cloud_download_rejects_mtime_change_beyond_rounding(self):
        path = self.photo()
        self.configure()
        self.cloud_photo(path, new_mtime=1100)
        self.assertCode('FILE_CHANGED', self.service.list_latest_photos)

    def test_cloud_download_requires_matching_second_digest(self):
        path = self.photo()
        self.configure()
        self.cloud_photo(path)
        original = self.service._read
        def changed(fd, name):
            return dict(original(fd, name), sha256='0' * 64)
        with patch.object(self.service, '_read', side_effect=changed):
            self.assertCode('FILE_CHANGED', self.service.list_latest_photos)

    def test_cloud_download_incomplete_does_not_substitute_older_photo(self):
        path = self.photo()
        self.photo('older.jpg', modified=10)
        self.configure()
        calls = self.cloud_photo(path, keep_dataless=True)
        self.assertCode('CLOUD_UNAVAILABLE', self.service.list_latest_photos)
        self.assertEqual(len(calls), 2)

    def test_cloud_download_error_stops_before_read_or_retry(self):
        path = self.photo()
        self.configure()
        self.cloud_photo(path)
        with patch('app.personal_connector._hash_source', side_effect=OSError('private')) as read:
            self.assertCode('CLOUD_UNAVAILABLE', self.service.list_latest_photos)
            read.assert_called_once()

    def test_local_file_time_change_during_read_is_still_refused(self):
        path = self.photo()
        self.configure()
        from app.personal_connector import _hash_source
        def changed(source, **kwargs):
            result = _hash_source(source, **kwargs)
            os.utime(path, ns=(200, 200))
            return result
        with patch('app.personal_connector._hash_source', side_effect=changed):
            self.assertCode('FILE_CHANGED', self.service.list_latest_photos)

    def test_existing_reference_never_materializes_or_rebinds(self):
        path = self.photo()
        self.configure()
        token = self.service.list_latest_photos()['files'][0]['file_id']
        self.cloud_photo(path)
        with patch.object(self.service, '_materialize') as materialize:
            self.assertCode('FILE_CHANGED', lambda: self.service.verify_file(token))
            materialize.assert_not_called()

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


class PersonalConnectorLoginTests(unittest.TestCase):
    def setUp(self):
        from scripts.personal_connector_service import RelayService, CONFIRMATION
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        home = Path(self.temp.name).resolve()
        # launchctl is simulated. The paths in its plist belong to this
        # fixture too, regardless of how the test runner installed Python.
        self.project = home / 'project'
        for relative in ('.venv/bin/python', 'scripts/personal_connector_relay.py'):
            path = self.project / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        self.enterContext(patch('scripts.personal_connector_service.PROJECT', self.project))
        folder = home/'fixture'
        folder.mkdir()
        self.now = 1000
        self.connector = PersonalConnector(home/'private', clock=lambda: self.now)
        self.connector.control({'action':'configure','confirmed':True,'root':str(folder)})
        self.connector.control({'action':'enable','confirmed':True})
        self.approve = CONFIRMATION
        self.calls = []
        self.pid = None
        self.service = RelayService(connector=self.connector, agents=home/'LaunchAgents', runner=self.run_ctl)

    def run_ctl(self, cmd, **kwargs):
        from scripts.personal_connector_service import definition
        self.assertEqual(cmd[0], '/bin/launchctl')
        self.calls.append(cmd[1])
        if cmd[1]=='bootstrap':
            self.assertEqual(cmd[2:], [self.service.domain, str(self.service.target)])
            self.pid = 42
        elif cmd[1]=='print':
            self.assertEqual(cmd[2], self.service.job)
            if not self.pid:
                return SimpleNamespace(returncode=113, stdout='')
            args = definition()['ProgramArguments']
            text = '\n'.join([f'path = {self.service.target}', 'state = running', 'program = '+args[0],
                              'arguments = {', *args, '}', f'pid = {self.pid}'])
            return SimpleNamespace(returncode=0, stdout=text)
        else:
            self.assertEqual(cmd[1], 'print-disabled')
        return SimpleNamespace(returncode=0, stdout='')

    def test_exact_consent_and_no_keychain_values(self):
        import plistlib
        from scripts.personal_connector_service import definition
        with self.assertRaises(ValueError): self.service.install('ano')
        self.assertFalse(self.calls)
        state = self.service.install(self.approve)
        self.assertTrue(state['loaded'])
        self.assertFalse(state['online'])
        spec = plistlib.loads(self.service.target.read_bytes())
        self.assertEqual(spec,definition())
        self.assertEqual(spec['WorkingDirectory'], str(self.project))
        self.assertEqual(spec['ProgramArguments'][0], str(self.project / '.venv/bin/python'))
        self.assertEqual(spec['ProgramArguments'][3], str(self.project / 'scripts/personal_connector_relay.py'))
        self.assertTrue(spec['KeepAlive'] and spec['RunAtLoad'])
        self.assertGreaterEqual(spec['ThrottleInterval'],10)
        self.assertEqual(spec['ProgramArguments'][-2:], ['run','--confirmed'])
        self.assertEqual(set(spec['EnvironmentVariables']),{'PATH','TZ'})
        self.assertEqual(self.service.target.stat().st_mode & 0o777,0o600)
        self.service.install(self.approve)
        self.assertEqual(self.calls.count('bootstrap'),1)

    def test_missing_project_python_stops_before_installation(self):
        project = self.project.parent / 'without-venv'
        (project / 'scripts').mkdir(parents=True)
        (project / 'scripts/personal_connector_relay.py').touch()
        with patch('scripts.personal_connector_service.PROJECT', project):
            with self.assertRaisesRegex(RuntimeError, 'Chybí projektový Python'):
                self.service.install(self.approve)
        self.assertFalse(self.service.target.exists())
        self.assertNotIn('bootstrap', self.calls)

    def test_heartbeat_must_belong_to_current_process_and_generation(self):
        from app.personal_connector_worker import ConnectorWorker
        worker=ConnectorWorker(SimpleNamespace(call=lambda *a:{}),self.connector)
        self.service.install(self.approve)
        with patch('app.personal_connector_worker.os.getpid',return_value=42):
            worker.once()
        self.assertTrue(self.service.status()['online'])
        self.pid = 43
        self.assertFalse(self.service.status()['online'])
        self.pid = 42
        self.now += 91
        self.assertFalse(self.service.status()['online'])
        self.now -= 91
        self.connector.control({'action':'disable','confirmed':True})
        self.assertFalse(self.service.status()['online'])
        self.connector.control({'action':'enable','confirmed':True})
        self.assertFalse(self.service.status()['online'])

    def test_foreign_file_symlink_or_job_is_preserved(self):
        target = self.service.target
        target.parent.mkdir()
        target.write_text('other')
        with self.assertRaises(ValueError): self.service.install(self.approve)
        self.assertEqual(target.read_text(),'other')
        self.service.target = target.with_name('symlink.plist')
        self.service.target.symlink_to(target)
        with self.assertRaises(ValueError): self.service.install(self.approve)
        self.service.target = target.with_name('missing.plist')
        self.pid=77
        with self.assertRaises(ValueError): self.service.install(self.approve)
        self.assertNotIn('bootstrap',self.calls)

    def test_timeout_checks_actual_job_without_second_bootstrap(self):
        import subprocess
        def uncertain(cmd,**kwargs):
            result=self.run_ctl(cmd,**kwargs)
            if cmd[1]=='bootstrap': raise subprocess.TimeoutExpired(cmd,15)
            return result
        self.service.runner=uncertain
        self.assertTrue(self.service.install(self.approve)['loaded'])
        self.assertEqual(self.calls.count('bootstrap'),1)

    def test_second_worker_cannot_read_credentials_and_disabled_waits(self):
        from scripts.personal_connector_relay import serve
        from app.file_persistence import FileLockTimeoutError, exclusive_file_lock
        from unittest.mock import Mock
        credentials=Mock()
        with exclusive_file_lock(self.connector.private_root/'relay-process',timeout=0):
            with self.assertRaises(FileLockTimeoutError): serve(self.connector, credentials)
            with self.assertRaises(FileLockTimeoutError): serve(self.connector, credentials, once=True)
            with self.assertRaises(FileLockTimeoutError): self.service.install(self.approve)
        self.connector.control({'action':'disable','confirmed':True})
        with patch('scripts.personal_connector_relay.time.sleep',side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt): serve(self.connector,credentials)
        credentials.load.assert_not_called()
        self.assertNotIn('bootstrap',self.calls)

    def test_registered_installer_denies_plain_confirmation(self):
        from app.workflows.commands import run_workflow_command_text
        from unittest.mock import Mock
        runner = Mock()
        result = run_workflow_command_text(command_id='install_personal_connector_service',
            user_confirmed=True, confirmation_text='ano',runner=runner)
        self.assertIn(self.approve,result)
        runner.assert_not_called()
