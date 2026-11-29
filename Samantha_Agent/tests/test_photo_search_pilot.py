"""P0 bounds, private receipts and uncertain launch recovery, no Photos access."""
import json
from pathlib import Path
import plistlib
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4

from app.photo_search_pilot import BUNDLE, SOURCE, PhotoPilotError, PhotoSearchPilot, digest, validate


class PhotoSearchPilotTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.calls = []
        self.fail = False
        self.pilot = PhotoSearchPilot(self.root, runner=self.run_command)
        app = self.root/'Pilot.app'; self.binary = app/'Contents/MacOS/Pilot'
        self.binary.parent.mkdir(parents=True); self.binary.write_bytes(b'synthetic native program')
        info = app/'Contents/Info.plist'; info.write_bytes(b'synthetic plist')
        ent = self.root/'entitlements.plist'; ent.write_bytes(b'synthetic entitlements')
        (self.root/'build.json').write_text(json.dumps({'app': str(app), 'binary': str(self.binary),
            'source_sha256': digest(SOURCE), 'binary_sha256': digest(self.binary),
            'info_sha256': digest(info), 'entitlements_sha256': digest(ent)}))

    def run_command(self, args, **kwargs):
        self.calls.append(args)
        return subprocess.CompletedProcess(args, 1 if self.fail else 0, '', '')

    def payload(self, operation='search', **kwargs):
        fields = {'query': 'moře', 'limit': 20} if operation == 'search' else {}
        return {'schema': 1, 'request_id': str(uuid4()), 'operation': operation, **fields, **kwargs}

    def test_only_explicit_read_operations(self):
        for op in ['delete', 'import', 'edit', 'duplicate', 'make', 'execute', None, [], {}]:
            with self.subTest(op=op), self.assertRaises(PhotoPilotError): validate(self.payload(op))

    def test_unchanged_explicit_build_reuses_verified_artifact(self):
        self.assertEqual(self.pilot.build(confirmed=True), {'built': True, 'reused': True})
        self.assertEqual(self.calls, [])

    def test_explicit_rebuild_still_rejects_modified_native_artifact(self):
        self.binary.write_bytes(b'untrusted change')
        with self.assertRaises(PhotoPilotError): self.pilot.build(confirmed=True)
        self.assertFalse((self.root/'build_history').exists())
        self.assertEqual(self.calls, [])

    def test_invalid_limits_rejected_before_launch(self):
        for limit in [0, 101, True, 1.5, '20']:
            with self.subTest(limit=limit), self.assertRaises(PhotoPilotError):
                self.pilot.request('search', confirmed=True, query='moře', limit=limit)
        self.assertEqual(self.calls, [])

    def test_query_is_data_and_not_trimmed_or_interpreted_as_code(self):
        query = 'moře " & do shell script "unexpected'
        p = self.payload(query=query)
        self.assertEqual(validate(p)['query'], query)
        self.pilot.request('search', confirmed=True, query=query, limit=20)
        self.assertNotIn(query, self.calls[0])
        request = json.loads(next((self.root/'requests').glob('*/request.json')).read_text())
        self.assertEqual(request['query'], query)

    def test_blank_control_or_long_query_rejected(self):
        for q in ['', ' ', 'bird\ncommand', 'x'*201]:
            with self.subTest(q=q[:20]), self.assertRaises(PhotoPilotError): validate(self.payload(query=q))

    def test_export_bounds_unique_known_shape_and_real_boolean(self):
        good = self.payload('export', asset_ids=['ID1'], allow_cloud=False)
        self.assertIs(validate(good), good)
        for fields in [{'asset_ids': []}, {'asset_ids': ['a']*2}, {'asset_ids': list(map(str, range(21)))},
                       {'allow_cloud': 1}, {'asset_ids': [None]}]:
            with self.subTest(fields=fields), self.assertRaises(PhotoPilotError): validate({**good, **fields})

    def test_dates_require_order_timezone_and_bounded_interval(self):
        good = self.payload('sample', limit=20, start='2026-10-31T23:00:00Z', end='2026-11-30T23:00:00Z')
        validate(good)
        for fields in [{'start': 'bad'}, {'end': good['start']}, {'start': '2026-01-01T00:00:00'},
                       {'end': '2028-01-01T00:00:00Z'}]:
            with self.subTest(fields=fields), self.assertRaises(PhotoPilotError): validate({**good, **fields})

    def test_confirmation_precedes_any_launch(self):
        with self.assertRaises(PhotoPilotError): self.pilot.request('authorize')
        with self.assertRaises(PhotoPilotError): self.pilot.build()
        self.assertEqual(self.calls, [])

    def test_replay_or_uncertain_launch_does_not_open_again(self):
        request_id = str(uuid4()); self.fail = True
        with self.assertRaises(PhotoPilotError): self.pilot.request('authorize', confirmed=True, request_id=request_id)
        self.assertTrue((self.root/'requests'/request_id/'submission.json').exists())
        self.fail = False
        result = self.pilot.request('authorize', confirmed=True, request_id=request_id)
        self.assertEqual(result['status'], 'pending'); self.assertEqual(len(self.calls), 1)

    def test_reusing_id_with_other_input_is_rejected(self):
        rid = str(uuid4())
        self.pilot.request('search', confirmed=True, request_id=rid, query='moře', limit=20)
        with self.assertRaises(PhotoPilotError):
            self.pilot.request('search', confirmed=True, request_id=rid, query='ptáci', limit=20)
        self.assertEqual(len(self.calls), 1)

    def test_binary_or_info_or_source_drift_blocks_native_execution(self):
        self.binary.write_bytes(b'changed')
        with self.assertRaises(PhotoPilotError): self.pilot.request('status', confirmed=True)
        self.assertEqual(self.calls, [])

    def test_symlink_root_and_private_response_are_rejected(self):
        link = self.root/'link'; link.symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(PhotoPilotError): PhotoSearchPilot(link)
        rid = self.pilot.request('status', confirmed=True)['request_id']
        target = self.root/'outside.json'; target.write_text('{}')
        (self.root/'requests'/rid/'response.json').symlink_to(target)
        with self.assertRaises(PhotoPilotError): self.pilot.result(rid)

    def response(self):
        rid = self.pilot.request('status', confirmed=True)['request_id']
        value = {'schema': 1, 'request_id': rid, 'operation': 'status', 'bundle_identifier': BUNDLE,
                 'status': 'status', 'authorization': 'authorized', 'library_writes': False,
                 'items': [{'asset_id': 'PRIVATE ID', 'created_at': 'PRIVATE DATE'}]}
        return rid, value

    def test_safe_receipt_does_not_leak_metadata(self):
        rid, value = self.response()
        (self.root/'requests'/rid/'response.json').write_text(json.dumps(value))
        result = self.pilot.result(rid)
        self.assertNotIn('PRIVATE', json.dumps(result)); self.assertNotIn('items', result)

    def test_wrong_response_identity_or_write_flag_is_rejected(self):
        rid, value = self.response()
        p = self.root/'requests'/rid/'response.json'
        for override in [{'library_writes': True}, {'request_id': str(uuid4())},
                         {'operation': 'export'}, {'bundle_identifier': 'other.app'}]:
            p.write_text(json.dumps({**value, **override}))
            with self.subTest(override=override), self.assertRaises(PhotoPilotError): self.pilot.result(rid)

    def test_unknown_fields_and_boolean_schema_rejected(self):
        for fields in [{'schema': True}, {'command': 'unexpected'}, {'request_id': '../../elsewhere'}]:
            with self.subTest(fields=fields), self.assertRaises(PhotoPilotError): validate(self.payload(**fields))


if __name__ == '__main__': unittest.main()
