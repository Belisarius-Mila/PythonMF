import concurrent.futures
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4

from app.french_tutor import FrenchTutor, TutorError, TutorConflict
from app.french_tutor_curriculum import VERBS


class FrenchTutorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name).resolve()
        self.catalog = self.base / 'catalog.json'
        self.items = [{'uid': 'vfr-0001', 'fr': 'parler', 'cz': 'mluvit', 'active': True},
                      {'uid': 'vfr-0002', 'fr': 'aller', 'cz': 'jít', 'active': True},
                      {'uid': 'vfr-0003', 'fr': 'fenêtre', 'cz': 'okno', 'active': True}]
        self.catalog.write_text(json.dumps({'items': self.items}))
        self.now = 1000000
        self.service = self.new_service()

    def new_service(self):
        return FrenchTutor(self.base / 'private', catalog=self.catalog,
                           audio_manifest=self.base / 'missing.json', clock=lambda: self.now)

    def start(self, topic='parler'):
        return self.service.action('start', dict(request_id=str(uuid4()), confirmed=True, topic=topic))

    def body(self, state, **extra):
        return dict(request_id=str(uuid4()), confirmed=True, lesson_id=state['lesson']['id'], revision=state['lesson']['revision'], **extra)

    def expected(self, state):
        ex = state['lesson']['exercise']
        if ex['key'].startswith('present:'):
            _, verb, index = ex['key'].split(':')
            return VERBS[verb]['forms'][int(index)]
        return next(i['fr'] for i in self.items if i['uid'] == ex['uid'])

    def finish(self, state):
        while not state['lesson']['complete']:
            if not state['lesson']['evaluation']:
                state = self.service.action('answer', self.body(state, answer=self.expected(state)))
            state = self.service.action('next', self.body(state))
        return state

    def test_read_only_open_creates_nothing(self):
        self.assertIsNone(self.service.state()['lesson'])
        self.assertEqual(self.service.operation(str(uuid4())), {'recorded': False})
        self.assertFalse(self.service.root.exists())

    def test_restart_recovers_exact_lesson_answer_and_analysis(self):
        state = self.start()
        state = self.service.action('answer', self.body(state, answer='PARLE.'))
        restored = self.new_service().state()
        self.assertEqual(restored, state)
        self.assertEqual(restored['lesson']['evaluation']['verdict'], 'correct')
        self.assertEqual(restored['progress'][0]['independent'], 1)
        self.assertEqual(self.service.db.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.service.root.stat().st_mode & 0o777, 0o700)

    def test_same_id_is_single_transaction_even_with_stale_revision(self):
        state = self.start()
        body = self.body(state, answer='parle')
        first = self.service.action('answer', body)
        self.assertEqual(self.service.action('answer', body), first)
        self.assertEqual(first['progress'][0]['attempts'], 1)
        self.assertTrue(self.service.operation(body['request_id'])['recorded'])
        with self.assertRaises(TutorConflict):
            self.service.action('answer', dict(body, answer='parles'))
        self.assertEqual(self.service.state(), first)

    def test_two_clients_cannot_grade_one_position_twice(self):
        state = self.start()
        bodies = [self.body(state, answer='parle') for _ in range(2)]
        def submit(body):
            try:
                return self.new_service().action('answer', body)['lesson']['evaluation']['verdict']
            except TutorConflict:
                return 'conflict'
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(submit, bodies))
        self.assertCountEqual(results, ['correct', 'conflict'])
        self.assertEqual(self.service.state()['progress'][0]['attempts'], 1)

    def test_failed_progress_write_rolls_back_answer_revision_and_receipt(self):
        state = self.start()
        body = self.body(state, answer='parle')
        with patch.object(self.service, '_record_progress', side_effect=RuntimeError('disk unavailable')):
            with self.assertRaises(RuntimeError):
                self.service.action('answer', body)
        self.assertEqual(self.service.state(), state)
        self.assertFalse(self.service.operation(body['request_id'])['recorded'])

    def test_hint_and_chat_do_not_drop_answer_and_are_not_independent_success(self):
        state = self.start()
        self.assertNotIn('hint', state['lesson']['exercise'])
        self.assertTrue(state['lesson']['grammar']['hidden'])
        state = self.service.action('chat', self.body(state, text='Můžeš mi napsat program?'))
        self.assertEqual(state['progress'], [])
        self.assertIn('Nemá nástroje pro vývoj', state['lesson']['messages'][-1]['text'])
        state = self.service.action('hint', self.body(state))
        self.assertEqual(state['lesson']['exercise']['hint'], 'parle')
        self.assertEqual(len(state['lesson']['grammar']['forms']), 6)
        state = self.service.action('answer', self.body(state, answer='parle'))
        self.assertTrue(state['lesson']['evaluation']['helped'])
        self.assertEqual(state['progress'][0]['independent'], 0)
        self.assertEqual(state['progress'][0]['helped'], 1)

    def test_wrong_form_reappears_after_other_questions_and_next_lesson(self):
        state = self.start()
        first = state['lesson']['exercise']['key']
        state = self.service.action('answer', self.body(state, answer='parlons'))
        self.assertEqual(state['lesson']['evaluation']['verdict'], 'incorrect')
        self.assertEqual(state['progress'][0]['misses'], 1)
        keys = []
        for _ in range(3):
            state = self.service.action('next', self.body(state))
            keys.append(state['lesson']['exercise']['key'])
            state = self.service.action('answer', self.body(state, answer='erreur' if keys[-1] == first else self.expected(state)))
        self.assertNotIn(first, keys[:2])
        self.assertEqual(keys[2], first)
        while not state['lesson']['complete']:
            if not state['lesson']['evaluation']:
                if state['lesson']['exercise']['key'] == first:
                    state = self.service.action('hint', self.body(state))
                state = self.service.action('answer', self.body(state, answer=self.expected(state)))
            state = self.service.action('next', self.body(state))
        # A helped correction is due sooner than independent successes.
        self.now += 86400
        next_state = self.start()
        self.assertEqual(next_state['lesson']['exercise']['key'], first)

    def test_uncertain_vocabulary_or_translation_is_not_a_proven_mistake(self):
        for topic in ('vocabulary', 'sentences'):
            with self.subTest(topic=topic):
                other = self.new_service()
                other.root = self.base / topic
                other.db = other.root / 'lessons.sqlite3'
                state = other.action('start', dict(request_id=str(uuid4()), confirmed=True, topic=topic))
                result = other.action('answer', self.body(state, answer='jiná varianta'))
                self.assertEqual(result['lesson']['evaluation']['verdict'], 'check')
                self.assertEqual(result['progress'][0]['misses'], 0)
                self.assertEqual(result['progress'][0]['checks'], 1)

    def test_catalog_revision_and_frozen_exercise_survive_source_change(self):
        original = self.catalog.read_bytes()
        state = self.start()
        self.assertEqual(self.catalog.read_bytes(), original)
        self.items[0]['fr'] = 'autre'
        self.catalog.write_text(json.dumps({'items': self.items}))
        restored = self.new_service().state()
        self.assertNotEqual(restored['catalog_revision'], restored['lesson']['catalog_revision'])
        self.assertEqual(restored['lesson']['exercise'], state['lesson']['exercise'])
        result = self.new_service().action('answer', self.body(restored, answer='parle'))
        self.assertEqual(result['lesson']['evaluation']['verdict'], 'correct')

    def test_strict_scope_revision_and_required_answer(self):
        for extra in ({'learner_id': 'mila'}, {'model': 'anything'}, {'root': '/tmp'}, {'sql': 'DROP TABLE lessons'}):
            with self.assertRaises(TutorError):
                self.service.action('start', dict(request_id=str(uuid4()), confirmed=True, topic='parler', **extra))
        self.assertFalse(self.service.root.exists())
        state = self.start()
        with self.assertRaises(TutorConflict):
            self.start()
        with self.assertRaises(TutorConflict):
            self.service.action('next', self.body(state))
        with self.assertRaises(TutorError):
            self.service.action('answer', self.body(state, answer=' '))
        with self.assertRaises(TutorConflict):
            self.service.action('hint', dict(self.body(state), revision=50))
        with self.assertRaises(TutorError):
            self.service.action('develop', self.body(state))
        self.assertEqual(self.service.state(), state)

    def test_audio_is_exact_french_source_and_digest_not_client_path(self):
        raw = b'fixture-mp3'
        rel = 'assets/vocabulary-fr-audio/fr-fr-henri-neural/' + 'a' * 64 + '.mp3'
        path = self.base / rel
        path.parent.mkdir(parents=True)
        path.write_bytes(raw)
        self.service.assets_root = self.base
        self.service.audio = {'items': {'vfr-0001': {'fr': rel, 'sourceFr': 'parler'}}, 'assetSha256': {rel: hashlib.sha256(raw).hexdigest()}}
        self.assertEqual(self.service.audio_bytes('vfr-0001'), raw)
        for uid in ('../../catalog.json', 'vfr-0002', 'vfr-0001/../../catalog.json'):
            with self.assertRaises(TutorError):
                self.service.audio_bytes(uid)
        path.write_bytes(b'changed')
        with self.assertRaises(TutorError):
            self.service.audio_bytes('vfr-0001')

    def test_totals_include_skills_outside_the_hundred_item_overview(self):
        items = [dict(uid=f"vfr-{n:04d}", fr=f"mot{n}", cz=f"slovo{n}", active=True) for n in range(1, 102)]
        self.catalog.write_text(json.dumps({"items": items}))
        service = self.new_service()
        by_uid = {i["uid"]: i["fr"] for i in items}
        for _ in range(11):
            state = service.action('start', dict(request_id=str(uuid4()), confirmed=True, topic='vocabulary'))
            while not state['lesson']['complete']:
                state = service.action('answer', self.body(state, answer=by_uid[state['lesson']['exercise']['uid']]))
                state = service.action('next', self.body(state))
        self.assertEqual(len(state['progress']), 100)
        self.assertEqual(state['totals']['attempts'], 110)
        self.assertEqual(state['totals']['independent'], 110)
        self.assertEqual(state['totals']['misses'], 0)
        self.assertTrue(all(' — ' in p['label'] for p in state['progress']))

    def test_database_symlink_is_rejected(self):
        target = self.base / 'foreign.sqlite'
        target.write_bytes(b'do not change')
        self.service.root.mkdir()
        self.service.db.symlink_to(target)
        with self.assertRaises(TutorError):
            self.service.state()
        with self.assertRaises(TutorError):
            self.start()
        self.assertEqual(target.read_bytes(), b'do not change')

    def test_real_catalog_can_complete_all_first_phase_topics_without_source_writes(self):
        service = FrenchTutor(self.base / 'real')
        catalog = Path(__file__).resolve().parents[2] / 'docs/data/vocabulary-fr-v2.json'
        digest = hashlib.sha256(catalog.read_bytes()).hexdigest()
        state = service.state()
        self.assertGreater(state['vocabulary_count'], 500)
        self.assertFalse(state['live_teacher'])
        for topic in state['topics']:
            lesson = service.action('start', dict(request_id=str(uuid4()), confirmed=True, topic=topic['id']))
            while not lesson['lesson']['complete']:
                lesson = service.action('hint', self.body(lesson))
                lesson = service.action('answer', self.body(lesson, answer=lesson['lesson']['exercise']['hint']))
                lesson = service.action('next', self.body(lesson))
        self.assertEqual(len(service.state()['history']), 4)
        self.assertEqual(hashlib.sha256(catalog.read_bytes()).hexdigest(), digest)


if __name__ == '__main__':
    unittest.main()
