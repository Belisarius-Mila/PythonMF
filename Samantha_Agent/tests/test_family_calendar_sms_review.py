from __future__ import annotations

from datetime import timedelta
import json
import unittest
from unittest.mock import Mock, patch

from tests import test_family_calendar_hourly as fixtures
from app.family_calendar_sms_monitor import inspect_calendar_sms
from app.family_calendar_sms_review import review_sms_incident
from app.family_calendar_sms_transport import SMSOutcome
from app.file_persistence import atomic_write_json, exclusive_file_lock


class SMSReviewTests(unittest.TestCase):
    setUp = fixtures.PersonalCalendarSMSTests.setUp
    active = fixtures.PersonalCalendarSMSTests.active

    def unknown(self):
        self.active(); self.adapter.fail = True; self.service.tick()
        self.adapter.verify = Mock(return_value=SMSOutcome('unknown'))
        return inspect_calendar_sms(self.service)['issues'][0]

    def act(self, item, action, **changes):
        return review_sms_incident(service=self.service, action=action,
            incident_ref=item['incident_ref'], fingerprint=item['fingerprint'], confirmed=True, **changes)

    def test_exact_verification_resolves_one_original_and_never_resends(self):
        item = self.unknown(); calls = len(self.adapter.calls)
        record = dict(self.service._ledger()['records'][item['incident_ref']])
        self.adapter.verify.return_value = SMSOutcome('delivered', 6, 'RCS')
        result = self.act(item, 'verify')
        self.assertTrue(result['ok']); self.assertFalse(result['transport_called'])
        updated = self.service._ledger()['records'][item['incident_ref']]
        self.assertEqual(updated['state'], 'delivered')
        self.assertEqual(updated['resolved_from_state'], 'unknown')
        for field in ('phone', 'text', 'anchor', 'at', 'event_key', 'attempt', 'policy'):
            self.assertEqual(updated[field], record[field])
        self.assertEqual(result['sms_monitor']['active_problem_count'], 1)
        self.assertEqual(result['sms_monitor']['archive_count'], 1)
        self.assertEqual(result['sms_monitor']['archive'][0]['archive_reason'], 'resolved')
        self.assertEqual(len(self.adapter.calls), calls)
        self.assertEqual(self.adapter.verify.call_args.kwargs['sent_at'].isoformat(), record['at'])
        self.service.tick(); self.assertEqual(len(self.adapter.calls), calls)

    def test_unproven_or_failed_probe_cannot_close_or_change_receipt(self):
        item = self.unknown(); before = self.service.repo.path.read_bytes()
        for outcome in (SMSOutcome('unknown'), SMSOutcome('delivered', 5, 'RCS'),
                        SMSOutcome('delivered', 6, 'iMessage')):
            self.adapter.verify.return_value = outcome
            result = self.act(item, 'verify')
            self.assertFalse(result['ok']); self.assertFalse(result['writes_performed'])
            self.assertEqual(self.service.repo.path.read_bytes(), before)
        self.adapter.verify.side_effect = OSError('PRIVATE phone body')
        result = self.act(item, 'verify')
        self.assertNotIn('PRIVATE', json.dumps(result))
        self.assertEqual(self.service.repo.path.read_bytes(), before)

    def test_known_sent_row_must_not_be_replaced_by_another_matching_row(self):
        self.active(); self.service.tick()
        item = inspect_calendar_sms(self.service)['pending_verifications'][0]
        self.adapter.verify = Mock(return_value=SMSOutcome('delivered', 7, 'RCS'))
        before = self.service.repo.path.read_bytes()
        self.assertFalse(self.act(item, 'verify')['ok'])
        self.assertEqual(self.service.repo.path.read_bytes(), before)
        self.adapter.verify.return_value = SMSOutcome('delivered', 6, 'RCS')
        self.assertTrue(self.act(item, 'verify')['ok'])

    def test_close_unknown_preserves_uncertainty_and_reopen_never_enables_send(self):
        item = self.unknown(); calls = len(self.adapter.calls)
        result = self.act(item, 'close'); self.assertTrue(result['ok'])
        record = self.service._ledger()['records'][item['incident_ref']]
        self.assertEqual(record['state'], 'unknown')
        archived = result['sms_monitor']['archive'][0]
        self.assertEqual(archived['archive_reason'], 'closed')
        self.assertIn('Doručení tím není potvrzené', archived['reason'])
        self.service.tick(); self.assertEqual(len(self.adapter.calls), calls)
        result = self.act(archived, 'reopen')
        self.assertTrue(result['ok']); self.assertEqual(result['sms_monitor']['active_problem_count'], 2)
        self.service.tick(); self.assertEqual(len(self.adapter.calls), calls)

    def test_close_not_sent_prevents_scheduled_retry_but_does_not_stop_other_events(self):
        self.active(); self.adapter.offline = True; self.service.tick()
        item = inspect_calendar_sms(self.service)['issues'][0]
        self.assertTrue(self.act(item, 'close')['ok'])
        self.adapter.offline = False; self.now += timedelta(hours=1, seconds=1)
        result = self.service.tick()
        self.assertEqual(result['run_status'], 'ok')
        self.assertEqual(len(self.adapter.calls), 1)
        record = self.service._ledger()['records'][item['incident_ref']]
        self.assertEqual(record['state'], 'cancelled')
        self.assertEqual(record['closed_from_state'], 'not_sent')
        self.assertEqual(record['attempt'], 1)

    def test_missing_attempt_can_be_closed_without_fabricating_a_send_and_reopened_safely(self):
        self.active(); self.now = self.now.replace(hour=10)
        item = inspect_calendar_sms(self.service)['issues'][0]
        result = self.act(item, 'close'); self.assertTrue(result['ok'])
        record = self.service._ledger()['records'][item['incident_ref']]
        self.assertEqual((record['state'], record['attempt']), ('cancelled', 0))
        self.service.tick(); self.assertEqual(len(self.adapter.calls), 1)
        view = inspect_calendar_sms(self.service)
        self.assertEqual(view['state'], 'closed'); self.assertEqual(view['today_closed_count'], 1)
        result = self.act(view['archive'][0], 'reopen')
        self.assertEqual(result['sms_monitor']['active_problem_count'], 1)
        self.assertEqual(self.service.tick()['run_status'], 'attention')
        self.assertEqual(len(self.adapter.calls), 1)

    def test_stale_fingerprint_rejects_close_after_real_state_changes(self):
        item = self.unknown()
        document = self.service._ledger(); document['records'][item['incident_ref']]['state'] = 'sent'
        atomic_write_json(self.service.repo.path, document)
        before = self.service.repo.path.read_bytes()
        result = self.act(item, 'close')
        self.assertEqual(result['status'], 'stale')
        self.assertEqual(self.service.repo.path.read_bytes(), before)
        self.adapter.verify.assert_not_called()

    def test_busy_or_unconfirmed_review_does_not_touch_evidence(self):
        item = self.unknown(); before = self.service.repo.path.read_bytes()
        with exclusive_file_lock(self.service.root/'worker', timeout=0):
            self.assertEqual(self.act(item, 'close')['status'], 'busy')
        result = review_sms_incident(service=self.service, action='close', incident_ref=item['incident_ref'],
            fingerprint=item['fingerprint'], confirmed=False)
        self.assertFalse(result['ok'])
        self.assertEqual(self.service.repo.path.read_bytes(), before)

    def test_storage_failure_is_unverified_and_does_not_invent_success(self):
        item = self.unknown(); before = self.service.repo.path.read_bytes()
        with patch.object(self.service.repo, 'transact', side_effect=OSError('PRIVATE')):
            result = self.act(item, 'close')
        self.assertFalse(result['ok']); self.assertIsNone(result['writes_performed'])
        self.assertNotIn('PRIVATE', json.dumps(result))
        self.assertEqual(self.service.repo.path.read_bytes(), before)

    def test_lost_completion_after_durable_close_is_read_back_without_repeating_action(self):
        item=self.unknown();original=self.service.repo.transact
        def lost(*args,**kwargs):
            original(*args,**kwargs)
            raise OSError('synthetic lost completion')
        with patch.object(self.service.repo,'transact',side_effect=lost):
            result=self.act(item,'close')
        self.assertFalse(result['ok']);self.assertIsNone(result['writes_performed'])
        self.assertEqual(result['sms_monitor']['archive_count'],1)
        before=self.service.repo.path.read_bytes()
        self.assertEqual(self.act(item,'close')['status'],'stale')
        self.assertEqual(self.service.repo.path.read_bytes(),before)

    def test_closed_uncertain_receipt_can_later_be_verified_without_resending(self):
        item = self.unknown(); result = self.act(item, 'close')
        self.adapter.verify.return_value = SMSOutcome('delivered', 6, 'RCS')
        result = self.act(result['sms_monitor']['archive'][0], 'verify')
        self.assertTrue(result['ok'])
        record = self.service._ledger()['records'][item['incident_ref']]
        self.assertEqual(record['state'], 'delivered')
        self.assertEqual(record['review_state'], 'closed')
        self.assertNotIn('reopen', result['sms_monitor']['archive'][0]['actions'])

    def test_expired_failed_receipt_stays_active_when_explicitly_returned_for_review(self):
        item=self.unknown();document=self.service._ledger()
        document['records'][item['incident_ref']]['state']='failed'
        atomic_write_json(self.service.repo.path,document);self.now+=timedelta(days=1)
        archived=next(i for i in inspect_calendar_sms(self.service)['archive'] if i['incident_ref']==item['incident_ref'])
        result=self.act(archived,'close')
        closed=next(i for i in result['sms_monitor']['archive'] if i['incident_ref']==item['incident_ref'])
        result=self.act(closed,'reopen')
        self.assertIn(item['incident_ref'],{i['incident_ref'] for i in result['sms_monitor']['issues']})
        self.assertEqual(self.service._ledger()['records'][item['incident_ref']]['state'],'failed')
        self.assertEqual(len(self.adapter.calls),2)

    def test_malformed_cancellation_fails_closed_instead_of_resuming_send(self):
        self.active(); self.now = self.now.replace(hour=10)
        item = inspect_calendar_sms(self.service)['issues'][0]; self.act(item, 'close')
        document = self.service._ledger(); del document['records'][item['incident_ref']]['review_state']
        atomic_write_json(self.service.repo.path, document)
        self.assertEqual(self.service.tick()['status'], 'unverified')
        self.assertEqual(self.adapter.calls, [])

    def test_registered_http_action_verifies_original_receipt_without_sending_or_private_output(self):
        import http.client
        import threading
        from http.server import ThreadingHTTPServer
        from app.cockpit import CockpitServer, COCKPIT_POST_ACTIONS
        item=self.unknown();self.adapter.verify.return_value=SMSOutcome('delivered',6,'RCS')
        self.assertTrue(any(x['path']=='/api/family-calendar/sms-review' for x in COCKPIT_POST_ACTIONS))
        with patch('app.family_calendar_sms_review.CalendarSMS',return_value=self.service):
            server=ThreadingHTTPServer(('127.0.0.1',0),CockpitServer().make_handler())
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            try:
                conn=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=10)
                payload={'action':'verify','incident_ref':item['incident_ref'],'fingerprint':item['fingerprint'],'confirmed':True}
                conn.request('POST','/api/family-calendar/sms-review',body=json.dumps(payload),headers={'Content-Type':'application/json'})
                response=conn.getresponse();data=json.loads(response.read());conn.close()
                self.assertEqual(response.status,200);self.assertTrue(data['ok']);self.assertFalse(data['transport_called'])
                self.assertNotIn('+420700000001',json.dumps(data));self.assertNotIn('Testovací osoba',json.dumps(data))
                self.assertEqual(len(self.adapter.calls),2)
            finally:
                server.shutdown();server.server_close();thread.join(timeout=5)


if __name__ == '__main__':
    unittest.main()
