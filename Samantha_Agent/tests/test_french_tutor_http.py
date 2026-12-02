import http.client
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
from uuid import uuid4
from types import SimpleNamespace

from app import cockpit
from app.french_tutor import FrenchTutor


class FrenchTutorHttpTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.tutor = FrenchTutor(Path(self.tmp.name).resolve() / 'private',
                                 teacher=SimpleNamespace(available=lambda: False))
        patched = patch('app.cockpit_french_tutor.service', return_value=self.tutor)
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

    def call(self, path, body=None, origin='same', host=None):
        connection = http.client.HTTPConnection('127.0.0.1', self.server.server_port)
        headers = {'Content-Type': 'application/json'}
        if host is not None:
            headers['Host'] = host
        if origin is not None:
            headers['Origin'] = 'http://' + self.host if origin == 'same' else origin
        connection.request('GET' if body is None else 'POST', path, body=None if body is None else json.dumps(body), headers=headers)
        response = connection.getresponse()
        status, result_headers, raw = response.status, dict(response.getheaders()), response.read()
        connection.close()
        return status, result_headers, raw

    def post(self, action, state=None, **extra):
        data = dict(request_id=str(uuid4()), confirmed=True, **extra)
        if state:
            data.update(lesson_id=state['lesson']['id'], revision=state['lesson']['revision'])
        status, headers, raw = self.call('/api/french-tutor/' + action, data)
        self.assertEqual(status, 200, raw)
        self.assertIn('no-store', headers['Cache-Control'])
        return json.loads(raw)

    def test_real_cockpit_routing_and_read_only_open(self):
        status, headers, raw = self.call('/ucitel-francouzstiny/')
        self.assertEqual(status, 200)
        self.assertIn('Francouzština'.encode(), raw)
        self.assertIn('frame-ancestors', headers['Content-Security-Policy'])
        self.assertIn('microphone=(self)', headers['Permissions-Policy'])
        status, _, raw = self.call('/api/french-tutor/state')
        self.assertEqual(status, 200)
        self.assertIsNone(json.loads(raw)['lesson'])
        self.assertFalse(self.tutor.root.exists())
        self.assertIn('href="/ucitel-francouzstiny/"', cockpit.COCKPIT_HTML)
        local_host = f'localhost:{self.server.server_port}'
        status, _, _ = self.call('/api/french-tutor/start', dict(request_id=str(uuid4()), confirmed=True, topic='parler'),
                                 origin='http://' + local_host, host=local_host)
        self.assertEqual(status, 200)


    def test_select_verb_tense_archive_and_start_another_topic_through_http(self):
        state=self.post('start',topic='verbs',verb='finir',tense='present')
        old=state['lesson']['id']
        state=self.post('answer',state,answer='finis')
        state=self.post('abandon',state)
        state=self.post('start',topic='verbs',verb='avoir',tense='future')
        self.assertIn('avoir',state['lesson']['title'])
        self.assertEqual(state['totals']['independent'],1)
        status,_,raw=self.call('/api/french-tutor/history/'+old)
        self.assertEqual(status,200)
        self.assertEqual(json.loads(raw)['attempts'][0]['answer'],'finis')
        status,_,raw=self.call('/ucitel-francouzstiny/')
        self.assertIn(b'id="changeTopicBtn"',raw)
        self.assertNotIn(b'id="abandonBtn"',raw)
        self.assertIn(b'class="primary" id="proposalBtn"',raw)

    def test_all_five_explicit_actions_and_receipt_recovery(self):
        state = self.post('start', topic='aller')
        state = self.post('chat', state, text='Prosím pomaleji.')
        state = self.post('hint', state)
        self.assertEqual(state['lesson']['exercise']['hint'], 'vais')
        state = self.post('answer', state, answer='vais')
        state = self.post('next', state)
        self.assertEqual(state['lesson']['position'], 1)
        self.assertEqual(state['progress'][0]['helped'], 1)
        status, _, raw = self.call('/api/french-tutor/state')
        self.assertEqual(json.loads(raw), state)
        status, _, raw = self.call('/api/french-tutor/operations/' + state['lesson']['id'])
        self.assertTrue(json.loads(raw)['recorded'])

    def test_missing_and_foreign_origin_never_creates_lesson(self):
        body = dict(request_id=str(uuid4()), confirmed=True, topic='parler')
        for origin in (None, 'https://foreign.invalid', 'http://' + self.host + '/page', 'http://' + self.host + '?x'):
            status, _, _ = self.call('/api/french-tutor/start', body, origin=origin)
            self.assertEqual(status, 403, origin)
        self.assertFalse(self.tutor.root.exists())

    def test_forged_scope_unknown_action_and_queries_rejected(self):
        body = dict(request_id=str(uuid4()), confirmed=True, topic='parler')
        for extra in ({'learner': 'someone'}, {'tools': ['shell']}, {'path': '/tmp'}, {'confirmed': False}):
            status, _, _ = self.call('/api/french-tutor/start', dict(body, **extra))
            self.assertEqual(status, 400)
        for path in ('/api/french-tutor/start?learner=other', '/api/french-tutor/develop'):
            status, _, _ = self.call(path, body)
            self.assertIn(status, (400, 404))
        self.assertFalse(self.tutor.root.exists())
        status, _, _ = self.call('/api/french-tutor/audio/../../secret')
        self.assertEqual(status, 400)

    def test_conflict_returns_explanation_and_does_not_consume_answer(self):
        state = self.post('start', topic='parler')
        self.post('hint', state)
        status, _, raw = self.call('/api/french-tutor/answer', dict(request_id=str(uuid4()), confirmed=True,
                                  lesson_id=state['lesson']['id'], revision=0, answer='parle'))
        self.assertEqual(status, 409)
        self.assertIn('mezitím', json.loads(raw)['message'])
        self.assertEqual(self.tutor.state()['progress'], [])

    def test_live_routes_topic_exit_history_transcript_proposal_and_speech(self):
        from tests.test_french_tutor import FakeTeacher, FakeVoice
        from contextlib import nullcontext
        import base64
        self.tutor.teacher=FakeTeacher();self.tutor.voice=FakeVoice();
        from tests.test_french_tutor import teacher_value
        def reply(payload):
            value=teacher_value(payload['action'])
            for exercise in value['exercises']:exercise['source_uids']=[]
            return {'value':value}
        self.tutor.teacher.handler=reply
        self.tutor.release_admission=nullcontext
        state=self.post('chat',lesson_id=None,revision=0,text='Procvičit parler.')
        # The real catalog has a different UID; the synthetic teacher must refer to a provided card.
        if state.get('operation',{}).get('status')=='rejected':
            self.fail('Fake teacher used an unknown fixture UID')
        state=self.post('start_proposal',lesson_id=None,revision=0,proposal_id=state['proposal']['id'])
        old=state['lesson']['id']
        state=self.post('transcribe',state,audio_base64=base64.b64encode(b'fixture').decode(),mime_type='audio/mp4')
        self.assertEqual(state['result']['text'],'je parle')
        state=self.post('speak',state,target='answer')
        status,headers,raw=self.call(state['result']['audio_url']);self.assertEqual(status,200);self.assertEqual(raw,b'fixture-mp3')
        self.assertIn('blob:',headers['Content-Security-Policy'])
        state=self.post('switch',state,topic='aller');self.assertNotEqual(state['lesson']['id'],old)
        status,_,raw=self.call('/api/french-tutor/history/'+old);self.assertEqual(status,200);self.assertEqual(json.loads(raw)['status'],'abandoned')
        state=self.post('abandon',state);self.assertTrue(state['lesson']['closed'])
        for path in ('history/../../secret','speech/../../secret'):
            self.assertEqual(self.call('/api/french-tutor/'+path)[0],400)
        body=dict(request_id=str(uuid4()),confirmed=True,lesson_id=state['lesson']['id'],revision=state['lesson']['revision'])
        for action in ('abandon','switch','start_proposal','transcribe','speak'):
            self.assertEqual(self.call('/api/french-tutor/'+action,body,origin='https://foreign.invalid')[0],403)


if __name__ == '__main__':
    unittest.main()
