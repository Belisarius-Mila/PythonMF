import concurrent.futures
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace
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
                           audio_manifest=self.base / 'missing.json', clock=lambda: self.now,
                           teacher=SimpleNamespace(available=lambda: False))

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
        service = FrenchTutor(self.base / 'real', teacher=SimpleNamespace(available=lambda: False))
        catalog = Path(__file__).resolve().parents[2] / 'docs/data/vocabulary-fr-v2.json'
        digest = hashlib.sha256(catalog.read_bytes()).hexdigest()
        state = service.state()
        self.assertGreater(state['vocabulary_count'], 500)
        self.assertFalse(state['live_teacher'])
        for topic in ('parler','aller','vocabulary','sentences'):
            lesson = service.action('start', dict(request_id=str(uuid4()), confirmed=True, topic=topic))
            while not lesson['lesson']['complete']:
                lesson = service.action('hint', self.body(lesson))
                lesson = service.action('answer', self.body(lesson, answer=lesson['lesson']['exercise']['hint']))
                lesson = service.action('next', self.body(lesson))
        self.assertEqual(len(service.state()['history']), 4)
        self.assertEqual(hashlib.sha256(catalog.read_bytes()).hexdigest(), digest)

    def test_all_vocabulary_verbs_and_maintained_infinitives_are_selectable(self):
        import csv
        service=FrenchTutor(self.base/'all-verbs',teacher=SimpleNamespace(available=lambda:False))
        state=service.state(); options={v['id']:v for v in state['verbs']}
        with (Path(__file__).resolve().parents[2]/'VocabularyFR/VerbeFR.csv').open(encoding='utf-8-sig',newline='') as source:
            infinitives={r['InfFR'] for r in csv.DictReader(source)}
        self.assertTrue(infinitives <= options.keys())
        linked={uid for v in options.values() for uid in v['source_uids']}
        self.assertTrue({i['uid'] for i in service.items if 'verb' in i.get('partOfSpeech',[])} <= linked)
        self.assertIn('passe_compose',{t['id'] for t in state['tenses']})
        self.assertTrue({'prepositions','conjunctions','numerals','custom'} <= {t['id'] for t in state['topics']})
        self.assertFalse(service.root.exists())

    def test_selected_verb_and_tense_have_separate_progress_and_frozen_grammar(self):
        state=self.service.action('start',dict(request_id=str(uuid4()),confirmed=True,topic='verbs',verb='être',tense='future'))
        old=state['lesson']['id']
        self.assertIn('futur simple',state['lesson']['title'])
        self.assertEqual(state['lesson']['exercise']['key'],'verb:être:future:0')
        state=self.service.action('answer',self.body(state,answer='serai'))
        self.assertEqual(state['lesson']['evaluation']['verdict'],'correct')
        self.assertIn('être',state['progress'][0]['label'])
        saved=state['lesson']['grammar']
        state=self.service.action('switch',self.body(state,topic='verbs',verb='être',tense='imperfect'))
        state=self.service.action('answer',self.body(state,answer='étais'))
        self.assertEqual(state['totals']['independent'],2)
        self.assertEqual(len(state['progress']),2)
        self.assertEqual(self.service.history_detail(old)['attempts'][0]['evaluation']['expected'],'serai')
        self.assertEqual(saved['example'],'je serai')
        self.assertEqual(state['lesson']['grammar']['example'],"j'étais")
        self.assertEqual(self.new_service().state(),state)

    def test_missing_paradigm_and_forged_selections_do_not_start_or_infer(self):
        for verb,tense in [('être','passe_compose'),('not-a-verb','present'),('être','not-a-tense')]:
            with self.subTest(verb=verb,tense=tense),self.assertRaises(TutorError):
                self.service.action('start',dict(request_id=str(uuid4()),confirmed=True,topic='verbs',verb=verb,tense=tense))
        self.assertFalse(self.service.root.exists())

    def test_defective_verb_only_asks_existing_person(self):
        state=self.service.action('start',dict(request_id=str(uuid4()),confirmed=True,topic='verbs',verb='falloir',tense='present'))
        self.assertEqual(state['lesson']['total'],1)
        self.assertEqual(state['lesson']['exercise']['prompt'],'il … (falloir)')
        state=self.service.action('answer',self.body(state,answer='faut'))
        self.assertEqual(state['lesson']['evaluation']['verdict'],'correct')

# Phase 2: provider seams are synthetic; no learner data, credentials or paid calls.
from contextlib import nullcontext
import base64
import threading
from app.french_tutor_teacher import CodexFrenchTeacher, validate_answer, SCHEMA
from app.french_tutor_voice import FrenchTutorVoice
from app import french_tutor_activation as activation


def teacher_value(action='chat', verdict='correct', issues=None):
    return {'reply':'Procvičíme přítomný čas.', 'topic_title':'Parler · vlastní lekce',
            'exercises':[] if action=='answer' else [dict(prompt='Já mluvím.',prompt_language='cs',instruction='Přelož francouzsky.',accepted_answers=['je parle'],hint='je parle',skill_key='present.parler.je',label='parler · já',source_uids=['vfr-0001'])],
            'grammar':dict(title='Parler',rule='První osoba má koncovku -e.',example='Je parle. — Mluvím.',forms=[dict(person='je',form='parle')]),
            'evaluation':dict(verdict=verdict if action=='answer' else 'not_applicable',message='Rozbor odpovědi.',expected='je parle',explanation='Přítomný čas.',issues=issues or [])}


class FakeTeacher:
    def __init__(self):self.calls=[];self.handler=None
    def available(self):return True
    def __call__(self,payload,context):
        self.calls.append(payload)
        if self.handler:return self.handler(payload)
        return {'value':teacher_value(payload['action'])}


class FakeVoice:
    def __init__(self):self.calls=[]
    def capabilities(self):return {'microphone':True,'speech_available':True}
    def transcribe(self,raw,mime):self.calls.append('transcribe');return {'text':'je parle','language':'fr'}
    def speak(self,text):self.calls.append(text);return b'fixture-mp3'


class FrenchTutorLiveTests(unittest.TestCase):
    start = FrenchTutorTests.start
    body = FrenchTutorTests.body
    new_service = FrenchTutorTests.new_service
    # Keep these tests separate from inherited foundation assertions.
    def setUp(self):
        FrenchTutorTests.setUp(self)
        self.teacher=FakeTeacher();self.voice=FakeVoice()

    def live(self):
        return FrenchTutor(self.base/'live',catalog=self.catalog,audio_manifest=self.base/'missing',teacher=self.teacher,voice=self.voice,release_admission=nullcontext,clock=lambda:self.now)

    def test_arbitrary_chat_theme_and_used_proposal_do_not_follow_new_topic(self):
        service=self.live()
        for text in ('Procvičování předložek místa formou doplňování vět.', 'Spojky v souvětí: parce que, quand, mais.', 'Číslovky nad sto, odpovídat slovně.'):
            state=service.state();lesson=state['lesson']
            state=service.action('chat',dict(request_id=str(uuid4()),confirmed=True,lesson_id=lesson['id'] if lesson else None,revision=lesson['revision'] if lesson else 0,text=text))
            self.assertEqual(self.teacher.calls[-1]['text'],text)
            self.assertIn('spojky',self.teacher.calls[-1]['planning_guidance'])
            state=service.action('start_proposal',dict(request_id=str(uuid4()),confirmed=True,lesson_id=state['lesson']['id'] if state['lesson'] else None,revision=state['lesson']['revision'] if state['lesson'] else 0,proposal_id=state['proposal']['id']))
            self.assertIsNone(state['proposal'])
            state=service.action('answer',self.body(state,answer='je parle',mode='writing',transcription_id=None))
            old=state['lesson']['id']
            state=service.action('abandon',self.body(state))
            self.assertTrue(state['lesson']['closed'])
            self.assertIsNone(state['proposal'])
            self.assertEqual(service.history_detail(old)['attempts'][0]['evaluation']['message'],'Rozbor odpovědi.')
        self.assertEqual(state['totals']['independent'],3)
        self.assertTrue(self.teacher.calls[-1]['previous_topics'])

    def test_unstarted_proposal_is_hidden_after_changing_topic_but_new_chat_can_plan(self):
        service=self.live()
        state=service.action('start',dict(request_id=str(uuid4()),confirmed=True,topic='parler'))
        state=service.action('chat',self.body(state,text='Připrav předložky.'))
        self.assertIsNotNone(state['proposal'])
        state=service.action('abandon',self.body(state))
        self.assertIsNone(state['proposal'])
        state=service.action('chat',self.body(state,text='Nově číslovky.'))
        self.assertIsNotNone(state['proposal'])

    def test_verb_audio_uses_elision_from_stored_paradigm(self):
        service=self.live()
        state=service.action('start',dict(request_id=str(uuid4()),confirmed=True,topic='verbs',verb='avoir',tense='present'))
        state=service.action('speak',self.body(state,target='form:0'))
        self.assertEqual(self.voice.calls,["j’ai"])
        self.assertTrue(state['lesson']['hinted'])
        self.assertEqual(self.teacher.calls,[])

    def test_topic_exit_preserves_graded_part_and_can_switch_without_finishing(self):
        state=self.start();old=state['lesson']['id']
        state=self.service.action('answer',self.body(state,answer='parle'))
        switched=self.service.action('switch',self.body(state,topic='aller'))
        self.assertNotEqual(switched['lesson']['id'],old)
        self.assertEqual(switched['totals']['attempts'],1)
        self.assertEqual(self.service.history_detail(old)['status'],'abandoned')
        self.assertEqual(len(self.service.history_detail(old)['attempts']),1)
        with self.assertRaises(TutorConflict):self.service.action('abandon',self.body(state))
        body=self.body(switched);done=self.service.action('abandon',body)
        self.assertTrue(done['lesson']['closed'])
        self.assertEqual(self.service.action('abandon',body),done)
        self.assertEqual(self.start('vocabulary')['totals']['attempts'],1)

    def test_chat_before_lesson_proposal_and_teacher_grading_are_idempotent(self):
        s=self.live();body=dict(request_id=str(uuid4()),confirmed=True,lesson_id=None,revision=0,text='Chci procvičovat parler.')
        state=s.action('chat',body);self.assertEqual(len(self.teacher.calls),1)
        s.action('chat',body);self.assertEqual(len(self.teacher.calls),1)
        state=s.action('start_proposal',dict(request_id=str(uuid4()),confirmed=True,lesson_id=None,revision=0,proposal_id=state['proposal']['id']))
        self.assertEqual(state['lesson']['topic'],'custom');self.assertEqual(state['lesson']['exercise']['prompt'],'Já mluvím.')
        body=self.body(state,answer='je parle',mode='writing',transcription_id=None)
        state=s.action('answer',body);s.action('answer',body)
        self.assertEqual(len(self.teacher.calls),2);self.assertEqual(state['totals']['independent'],1)
        self.assertIn('parler · já',state['progress'][0]['label'])
        with self.assertRaises(TutorConflict):s.action('answer',dict(body,answer='autre'))

    def test_unknown_provider_is_never_replayed_even_with_same_id(self):
        s=self.live();state=s.action('start',dict(request_id=str(uuid4()),confirmed=True,topic='parler'))
        self.teacher.handler=lambda p:(_ for _ in ()).throw(TimeoutError())
        body=self.body(state,answer='je parle')
        with self.assertRaises(RuntimeError):s.action('answer',body)
        self.assertTrue(s.operation(body['request_id'])['unknown'])
        duplicate=s.action('answer',body)
        self.assertEqual(duplicate['operation']['status'],'unknown');self.assertEqual(len(self.teacher.calls),1)
        with self.assertRaises(TutorConflict):s.action('answer',self.body(state,answer='je parle'))
        state=s.action('abandon',self.body(state));self.assertTrue(state['lesson']['closed'])

    def test_delivered_invalid_result_is_preserved_and_not_retried(self):
        s=self.live();self.teacher.handler=lambda p:{'answer':'{"broken":true}'}
        b=dict(request_id=str(uuid4()),confirmed=True,lesson_id=None,revision=0,text='Téma')
        self.assertEqual(s.action('chat',b)['operation']['status'],'rejected')
        s.action('chat',b);self.assertEqual(len(self.teacher.calls),1)
        with s._connect() as c:self.assertIn('broken',c.execute('SELECT result FROM effects').fetchone()[0])

    def test_user_can_abandon_while_teacher_runs_and_late_grade_stays_in_old_history(self):
        s=self.live();state=s.action('start',dict(request_id=str(uuid4()),confirmed=True,topic='parler'))
        entered=threading.Event();finish=threading.Event()
        def handler(p):entered.set();finish.wait(5);return {'value':teacher_value('answer')}
        self.teacher.handler=handler
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            task=pool.submit(s.action,'answer',self.body(state,answer='je parle'))
            self.assertTrue(entered.wait(2))
            closed=s.action('abandon',self.body(state));self.assertTrue(closed['lesson']['closed'])
            fresh=s.action('start',dict(request_id=str(uuid4()),confirmed=True,topic='aller'))
            finish.set();result=task.result(5)
        self.assertEqual(result['operation']['status'],'stale')
        self.assertEqual(result['lesson']['id'],fresh['lesson']['id']);self.assertEqual(result['totals']['attempts'],0)
        old=s.history_detail(state['lesson']['id']);self.assertEqual(old['unapplied'][0]['answer'],'je parle')
        self.assertEqual(old['unapplied'][0]['evaluation']['verdict'],'correct')

    def test_failed_proposal_rolls_back_old_topic_exit(self):
        s=self.live();state=s.action('start',dict(request_id=str(uuid4()),confirmed=True,topic='parler'))
        with self.assertRaises(TutorError):s.action('start_proposal',self.body(state,proposal_id=str(uuid4())))
        self.assertEqual(s.state(),state)

    def test_transcript_is_reviewed_separately_and_never_grades_spelling_or_pronunciation(self):
        s=self.live();state=s.action('start',dict(request_id=str(uuid4()),confirmed=True,topic='parler'))
        b=self.body(state,audio_base64=base64.b64encode(b'audio-data').decode(),mime_type='audio/webm')
        state=s.action('transcribe',b);s.action('transcribe',b)
        self.assertEqual(self.voice.calls,['transcribe']);self.assertEqual(state['totals']['attempts'],0)
        self.assertEqual(s.operation(b['request_id'])['result']['text'],'je parle')
        self.teacher.handler=lambda p:{'value':teacher_value('answer','incorrect',[dict(kind='spelling',detail='Neoprávněná pravopisná oprava'),dict(kind='pronunciation',detail='Nelze hodnotit')])}
        state=s.action('answer',self.body(state,answer='je parle',mode='spoken',transcription_id=b['request_id']))
        self.assertEqual(state['lesson']['evaluation']['verdict'],'check')
        self.assertEqual(state['lesson']['evaluation']['issues'],[]);self.assertEqual(state['totals']['misses'],0)
        self.assertTrue(state['progress'][0]['skill'].endswith(':spoken'))
        with s._connect() as c:
            requests=' '.join(r[0] for r in c.execute('SELECT request FROM effects'))
            self.assertNotIn('audio_base64',requests);self.assertNotIn(b['audio_base64'],requests)

    def test_speech_cache_still_marks_help_and_uses_server_text(self):
        s=self.live();state=s.action('start',dict(request_id=str(uuid4()),confirmed=True,topic='parler'))
        body=self.body(state,target='answer');state=s.action('speak',body);s.action('speak',body)
        state=s.action('speak',self.body(state,target='answer'))
        self.assertEqual(self.voice.calls,['parle']);self.assertTrue(state['lesson']['hinted'])
        self.assertEqual(s.speech_bytes(body['request_id']),b'fixture-mp3')
        with self.assertRaises(TutorError):s.action('speak',self.body(state,target='answer',text='client text'))

    def test_old_schema_get_is_read_only_and_first_mutation_migrates(self):
        state=self.start()
        with self.service._connect(write=True) as c:
            c.execute('ALTER TABLE lessons DROP COLUMN status');c.execute('DROP TABLE effects');c.execute('DROP TABLE speech_audio');c.execute('DROP TABLE skill_labels')
        before=self.service.db.read_bytes();self.service.state();self.assertEqual(self.service.db.read_bytes(),before)
        state=self.service.action('abandon',self.body(state));self.assertTrue(state['lesson']['closed'])
        with self.service._connect() as c:self.assertTrue(self.service._has_table(c,'effects'))

    def test_voice_decoder_rejects_long_audio_before_api_and_transcriber_disables_retries(self):
        import subprocess
        calls=[]
        voice=FrenchTutorVoice(client_factory=lambda: calls.append('api'))
        with patch('app.french_tutor_voice.shutil.which',return_value='/ffmpeg'),patch('app.french_tutor_voice.subprocess.run',return_value=SimpleNamespace(returncode=0,stdout=b'0'*(60*32000+2))):
            with self.assertRaises(TutorError):voice.transcribe(base64.b64encode(b'raw').decode(),'audio/webm')
        self.assertEqual(calls,[])
        class API:
            def create(self,**kw):calls.append(kw);return SimpleNamespace(text='Je parle.')
        client=SimpleNamespace(audio=SimpleNamespace(transcriptions=API()),close=lambda:None)
        voice=FrenchTutorVoice(client_factory=lambda:client,decoder=lambda raw:b'fixture-wav')
        self.assertEqual(voice.transcribe(base64.b64encode(b'raw').decode(),'audio/webm')['text'],'Je parle.')
        self.assertEqual(calls[0]['extra_body'],{'languages':['fr']});self.assertNotIn('prompt',calls[0])



def candidate_binding(evidence='data/private/french_tutor_test/proof.json'):
    return dict(label='Učitel francouzštiny Jana',preferred_model='gpt-6.1-terra',approved_models=[dict(model='gpt-6.1-terra',reasoning_effort='medium',cost_review='Synthetic bounded test; reviewed Standard pricing.',dry_run_evidence=evidence)])


class FrenchTutorRoleTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name).resolve()
        self.config=self.root/'config/agent_roles.json';self.config.parent.mkdir()
        self.config.write_text(json.dumps({'schema':1,'roles':{'french_tutor':candidate_binding()}}))

    def test_driver_uses_only_dedicated_role_and_disables_inherited_tools_and_skills(self):
        from tests.test_routine_tasks import FakeClient
        class Client(FakeClient):
            def list_models(self,**_):return [dict(model='gpt-6.1-terra',supportedReasoningEfforts=[dict(reasoningEffort='medium')])]
            def send_text(self,**kw):
                value=super().send_text(**kw);value.delivered=True;return value
        client=Client(answer=teacher_value())
        teacher=CodexFrenchTeacher(roles_path=self.config,client_factory=lambda:client)
        context=self.root/'empty';context.mkdir()
        teacher({'action':'chat','text':'Bonjour'},context)
        self.assertEqual(len(client.turns),1);start=client.starts[0];turn=client.turns[0]
        overrides=start['config_overrides']
        for feature in ('shell_tool','apps','multi_agent','hooks','memories','plugins','browser','computer_use','remote_plugin'):
            self.assertIs(overrides['features.'+feature],False)
        self.assertIs(overrides['mcp_servers.test_server.enabled'],False)
        self.assertEqual(overrides['project_doc_max_bytes'],0);self.assertEqual(overrides['web_search'],'disabled')
        self.assertEqual(start['base_instructions'],start['developer_instructions']);self.assertIs(start['ephemeral'],False)
        self.assertEqual(turn['permission_profile'],start['permission_profile'])
        self.assertFalse(overrides['permissions'][start['permission_profile']]['network']['enabled'])
        self.assertEqual(turn['service_tier_for_turn'],'default');self.assertEqual(turn['output_schema'],SCHEMA)
        self.assertNotIn('must-not-leak',turn['text']);self.assertEqual(turn['model'],'gpt-6.1-terra')
        self.config.write_text(json.dumps({'schema':1,'roles':{'release_executor':candidate_binding()}}))
        self.assertFalse(teacher.available())

    def test_trial_is_journaled_once_and_activation_requires_live_compatible_parser(self):
        ident=str(uuid4());calls=[]
        class Factory:
            def __init__(self,**_):pass
            def __call__(self,payload,context,*,on_event=None):
                on_event('sending','fake-thread');calls.append(payload);value=teacher_value();value['exercises'][0]['source_uids']=['vfr-0512']
                return {'answer':json.dumps(value),'selection':{'model':'gpt-6.1-terra'},'usage':{},'permission_profile':'data-only-test'}
        kwargs=dict(request_id=ident,confirmed=True,root=self.root/'activation',teacher_factory=Factory)
        proof=activation.probe(candidate_binding(),**kwargs);self.assertTrue(proof['accepted'])
        activation.probe(candidate_binding(),**kwargs);self.assertEqual(len(calls),1)
        with patch.object(activation,'http_call',return_value={}):
            with self.assertRaises(TutorError):activation.activation_plan(ident,root=self.root/'activation',config=self.config)
        live={'teacher_protocol':activation.PROTOCOL,'teacher_execution_digest':activation.execution_digest()}
        with patch.object(activation,'http_call',return_value=live),patch.object(activation,'consumer_readiness',return_value={'ready':False}):
            with self.assertRaises(TutorError):activation.activation_plan(ident,root=self.root/'activation',config=self.config)
        # Shared roles stay unchanged on either failed preparation.
        self.assertEqual(set(json.loads(self.config.read_text())['roles']),{'french_tutor'})

    def test_activation_preserves_existing_roles_and_rechecks_protocol_and_frozen_input(self):
        ident=str(uuid4());home=self.root/'activation'/ident;home.mkdir(parents=True)
        binding=candidate_binding();self.config.write_text(json.dumps({'schema':1,'roles':{'release_executor':binding}}))
        from app.file_persistence import atomic_write_json
        atomic_write_json(home/'proof.json',dict(accepted=True,execution_digest=activation.execution_digest(),binding=binding))
        live={'teacher_protocol':activation.PROTOCOL,'teacher_execution_digest':activation.execution_digest()}
        with patch.object(activation,'http_call',return_value=live),patch.object(activation,'consumer_readiness',return_value={'ready':True}):
            activation.activation_plan(ident,root=self.root/'activation',config=self.config)
            with patch.object(activation,'http_call',return_value={}):
                with self.assertRaises(TutorError):activation.activate(ident,confirmed=True,root=self.root/'activation',config=self.config)
            activation.activate(ident,confirmed=True,root=self.root/'activation',config=self.config)
        roles=json.loads(self.config.read_text())['roles'];self.assertEqual(roles['release_executor'],binding);self.assertEqual(roles['french_tutor'],binding)

    def test_copied_old_parser_blocks_activation_without_importing_or_modifying_it(self):
        copied=self.root/'runtime/app/communication/agent_roles.py';copied.parent.mkdir(parents=True)
        copied.write_text('KNOWN_ROLES = frozenset({"release_executor"})\n')
        receipt=self.root/'receipt.json';receipt.write_text(json.dumps({'runtime':str(self.root/'runtime')}))
        controller=SimpleNamespace(status=lambda:{'installed':True,'owned':True},receipt_path=receipt)
        result=activation.consumer_readiness(email_controller=controller,agents_dir=self.root/'no-agents')
        self.assertFalse(result['ready']);self.assertIn('upgrade',result['reason'])


class FrenchTutorReleaseCoordinationTests(unittest.TestCase):
    def test_release_refuses_an_active_teacher_provider_and_teacher_refuses_active_release(self):
        from app import french_tutor_activity as activity
        from app.communication import luna_release
        from app.file_persistence import exclusive_file_lock
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);provider=root/'data/private/french_tutor/provider-worker';provider.parent.mkdir(parents=True)
            self.assertFalse(activity.busy(root))
            with exclusive_file_lock(provider):
                self.assertTrue(activity.busy(root))
                with patch.object(luna_release,'PROJECT_ROOT',root):
                    with self.assertRaises(luna_release.LunaReleaseError):luna_release.audit_release(SimpleNamespace())
            self.assertFalse(activity.busy(root))
            store=SimpleNamespace(lock=nullcontext,load=lambda:{'state':next(iter(luna_release.ACTIVE_STATES))})
            with patch.object(activity,'LunaReleaseStore',return_value=store):
                with self.assertRaises(TutorConflict):
                    with activity.admission():self.fail('Provider must not be admitted')

class FrenchTutorRecoveryTests(unittest.TestCase):
    setUp = FrenchTutorLiveTests.setUp
    start = FrenchTutorTests.start
    body = FrenchTutorTests.body
    new_service = FrenchTutorTests.new_service
    live = FrenchTutorLiveTests.live
    def test_existing_teacher_turn_can_be_read_back_without_a_second_model_call(self):
        s=self.live();state=s.action('start',dict(request_id=str(uuid4()),confirmed=True,topic='parler'))
        self.teacher.handler=lambda p:(_ for _ in ()).throw(TimeoutError())
        body=self.body(state,answer='je parle')
        with self.assertRaises(RuntimeError):s.action('answer',body)
        reads=[]
        def recover(path):reads.append(path);return {'answer':json.dumps(teacher_value('answer')),'recovered':True}
        self.teacher.recover=recover
        receipt=s.operation(body['request_id']);self.assertTrue(receipt['recorded'])
        self.assertEqual(receipt['state']['totals']['attempts'],1)
        s.operation(body['request_id']);self.assertEqual(len(reads),1);self.assertEqual(len(self.teacher.calls),1)

    def test_unfinished_initial_chat_can_be_left_without_waiting_for_a_first_lesson(self):
        s=self.live();entered=threading.Event();finish=threading.Event()
        def handler(p):entered.set();finish.wait(5);return {'value':teacher_value()}
        self.teacher.handler=handler
        body=dict(request_id=str(uuid4()),confirmed=True,lesson_id=None,revision=0,text='První domluva')
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            task=pool.submit(s.action,'chat',body);self.assertTrue(entered.wait(2))
            fresh=s.action('switch',dict(request_id=str(uuid4()),confirmed=True,lesson_id=None,revision=0,topic='aller'))
            finish.set();result=task.result(5)
        self.assertEqual(fresh['lesson']['topic'],'aller');self.assertEqual(result['operation']['status'],'stale')
        self.assertIsNone(s.state()['proposal']);self.assertEqual(len(self.teacher.calls),1)

    def test_new_chat_can_be_recovered_after_a_closed_topic_without_losing_its_plan(self):
        s=self.live();state=s.action('start',dict(request_id=str(uuid4()),confirmed=True,topic='parler'))
        state=s.action('abandon',self.body(state))
        self.teacher.handler=lambda p:(_ for _ in ()).throw(TimeoutError())
        body=self.body(state,text='Teď chci jiné procvičování.')
        with self.assertRaises(RuntimeError):s.action('chat',body)
        self.teacher.recover=lambda p:{'answer':json.dumps(teacher_value())}
        receipt=s.operation(body['request_id']);self.assertTrue(receipt['recorded'])
        self.assertEqual(receipt['operation']['status'],'done');self.assertIsNotNone(receipt['state']['proposal'])
        self.assertEqual(len(self.teacher.calls),1)

    def test_teacher_wait_covers_observed_five_minute_lesson_and_timeout_reads_original_once(self):
        from app.codex_appserver import AppServerTimeout
        from tests.test_routine_tasks import FakeClient
        self.assertEqual(CodexFrenchTeacher().client_factory.keywords['timeout'],420)
        reads=[]
        class Client(FakeClient):
            def list_models(self,**_):return [dict(model='gpt-6.1-terra',supportedReasoningEfforts=[dict(reasoningEffort='medium')])]
            def send_text(self,**kw):
                self.turns.append(kw);kw['on_turn_accepted']('accepted-turn');raise AppServerTimeout('Synthetic original timeout')
        client=Client(answer=teacher_value());original_read=client.transport.request
        def read(method,args):
            if method!='thread/read':return original_read(method,args)
            reads.append(method)
            return {'thread':{'id':args['threadId'],'turns':[{'id':'accepted-turn','status':'completed','items':[{'type':'userMessage','clientId':client.turns[0]['client_message_id']},{'type':'agentMessage','phase':'final_answer','text':json.dumps(teacher_value())}]}]}}
        client.transport=SimpleNamespace(request=read)
        roles=self.base/'wait-roles.json';roles.write_text(json.dumps({'schema':1,'roles':{'french_tutor':candidate_binding()}}))
        context=self.base/'read-original-timeout'
        result=CodexFrenchTeacher(roles_path=roles,client_factory=lambda:client)({'action':'chat','text':'Synthetic'},context)
        self.assertTrue(result['recovered']);self.assertEqual(len(client.turns),1);self.assertEqual(reads,['thread/read'])
        self.assertTrue(json.loads((context/'intent.json').read_text())['recovered_after_timeout'])

    def test_readback_distinguishes_a_proven_running_turn_without_new_dispatch(self):
        root=self.base/'running-turn';root.mkdir()
        (root/'intent.json').write_text(json.dumps({'thread_id':'same-thread','turn_id':'same-turn','client_id':'same-client','selection':{},'permission_profile':'same-profile'}))
        reads=[]
        class Client:
            def __enter__(self):self.transport=self;return self
            def __exit__(self,*_):pass
            def request(self,method,args):
                reads.append(method);return {'thread':{'id':'same-thread','turns':[{'id':'same-turn','status':'inProgress','items':[{'type':'userMessage','clientId':'same-client'}]}]}}
        self.assertEqual(CodexFrenchTeacher(client_factory=Client).recover(root),{'pending':True})
        self.assertEqual(reads,['thread/read']);self.assertFalse((root/'response.json').exists())

    def test_receipt_reports_preparing_when_original_running_is_proven(self):
        service=self.live();state=service.action('start',dict(request_id=str(uuid4()),confirmed=True,topic='parler'))
        self.teacher.handler=lambda p:(_ for _ in ()).throw(TimeoutError())
        body=self.body(state,text='Synthetic original')
        with self.assertRaises(RuntimeError):service.action('chat',body)
        self.teacher.recover=lambda p:{'pending':True}
        receipt=service.operation(body['request_id'])
        self.assertTrue(receipt['pending']);self.assertFalse(receipt['unknown']);self.assertFalse(receipt['recorded'])
        self.assertEqual(receipt['operation']['message'],'Příprava podkladů, čekejte...')
        self.assertEqual(len(self.teacher.calls),1)

    def test_driver_preflight_failure_is_durable_and_proves_no_turn_dispatch(self):
        from app.french_tutor_teacher import TutorNotDispatched
        calls=[]
        def unavailable():calls.append('connect');raise ConnectionError('PRIVATE-PROVIDER-DETAIL')
        teacher=CodexFrenchTeacher(client_factory=unavailable)
        context=self.base/'preflight-failure'
        with self.assertRaises(TutorNotDispatched):teacher({'action':'chat','text':'Synthetic'},context)
        saved=json.loads((context/'intent.json').read_text())
        self.assertEqual(saved['dispatch_state'],'not_dispatched')
        self.assertEqual(saved['failure']['stage'],'connect');self.assertEqual(saved['failure']['error_type'],'ConnectionError')
        self.assertEqual(saved['failure']['origin']['function'],'unavailable')
        self.assertNotIn('PRIVATE-PROVIDER-DETAIL',(context/'intent.json').read_text())
        self.assertEqual(teacher.recover(context)['dispatch_state'],'not_dispatched')
        with self.assertRaises(TutorError):teacher({'action':'chat','text':'Synthetic'},context)
        self.assertEqual(calls,['connect'])

    def test_driver_failure_after_send_invocation_never_claims_not_dispatched(self):
        from tests.test_routine_tasks import FakeClient
        class Client(FakeClient):
            def list_models(self,**_):return [dict(model='gpt-6.1-terra',supportedReasoningEfforts=[dict(reasoningEffort='medium')])]
            def send_text(self,**kw):self.turns.append(kw);raise TimeoutError()
        client=Client(answer=teacher_value())
        roles=self.base/'test-roles.json';roles.write_text(json.dumps({'schema':1,'roles':{'french_tutor':candidate_binding()}}))
        teacher=CodexFrenchTeacher(roles_path=roles,client_factory=lambda:client)
        context=self.base/'uncertain-send'
        with self.assertRaises(TimeoutError):teacher({'action':'chat','text':'Synthetic'},context)
        saved=json.loads((context/'intent.json').read_text())
        self.assertEqual(saved['dispatch_state'],'dispatching');self.assertEqual(saved['failure']['stage'],'turn_start')
        self.assertIsNone(teacher.recover(context));self.assertEqual(len(client.turns),1)

    def test_known_preflight_rejection_is_terminal_and_does_not_repeat_the_request(self):
        from app.french_tutor_teacher import TutorNotDispatched
        service=self.live()
        self.teacher.handler=lambda p:(_ for _ in ()).throw(TutorNotDispatched('preflight','ConnectionError'))
        body=dict(request_id=str(uuid4()),confirmed=True,lesson_id=None,revision=0,text='Synthetic lesson')
        result=service.action('chat',body)
        self.assertEqual(result['operation']['status'],'rejected')
        self.assertIn('před odesláním',result['operation']['message'])
        self.assertTrue(service.operation(body['request_id'])['recorded'])
        self.assertEqual(result['pending_operations'],[])
        service.action('chat',body);self.assertEqual(len(self.teacher.calls),1)

    def test_unknown_text_survives_reload_and_only_explicit_topic_change_fences_it_off(self):
        service=self.live();state=service.action('start',dict(request_id=str(uuid4()),confirmed=True,topic='parler'))
        self.teacher.handler=lambda p:(_ for _ in ()).throw(TimeoutError())
        original=self.body(state,text='Synthetic original topic')
        with self.assertRaises(RuntimeError):service.action('chat',original)
        state=service.state();self.assertEqual(state['pending_operations'][0]['text'],original['text'])
        state=service.action('hint',self.body(state))
        with self.assertRaises(TutorConflict):service.action('chat',self.body(state,text='Must not repeat after a hint'))
        self.assertEqual(len(self.teacher.calls),1)
        state=service.action('abandon',self.body(state));self.assertEqual(state['pending_operations'],[])
        self.teacher.handler=None
        state=service.action('chat',self.body(state,text='Synthetic different topic'))
        self.assertEqual(state['operation']['status'],'done');self.assertEqual(len(self.teacher.calls),2)
        proposal=state['proposal']
        self.teacher.recover=lambda p:{'answer':json.dumps(teacher_value())}
        recovered=service.operation(original['request_id'])
        self.assertEqual(recovered['operation']['status'],'stale')
        self.assertEqual(service.state()['proposal'],proposal)
        history=service.history_detail(original['lesson_id'])
        self.assertTrue(any(x['text']==original['text'] for x in history['unapplied']))

    def test_driver_recovery_checks_exact_turn_and_client_without_start_or_resume(self):
        root=self.base/'persisted';root.mkdir()
        from app.file_persistence import atomic_write_json
        atomic_write_json(root/'intent.json',dict(thread_id='t',turn_id='v',client_id='c',selection={},permission_profile='profile'))
        calls=[]
        response={'thread':{'id':'t','turns':[{'id':'v','status':'completed','items':[{'type':'userMessage','clientId':'wrong'},{'type':'agentMessage','phase':'final_answer','text':json.dumps(teacher_value())}]}]}}
        class Client:
            def __enter__(self):return self
            def __exit__(self,*_):return False
            transport=SimpleNamespace(request=lambda method,params:(calls.append(method),response)[1])
        teacher=CodexFrenchTeacher(client_factory=Client)
        self.assertIsNone(teacher.recover(root));self.assertEqual(calls,['thread/read'])
        response['thread']['turns'][0]['items'][0]['clientId']='c'
        self.assertTrue(teacher.recover(root)['recovered'])
        self.assertEqual(calls,['thread/read','thread/read'])


class FrenchTutorLaunchdVoiceTests(unittest.TestCase):
    def test_homebrew_decoder_works_with_launchd_path_without_changing_environment(self):
        import os
        import wave
        import io
        from app.french_tutor_voice import decoder_path
        minimal='/usr/bin:/bin:/usr/sbin:/sbin'
        with patch.dict(os.environ,{'PATH':minimal,'OPENAI_API_KEY':'synthetic-test'}),patch('app.french_tutor_voice.shutil.which',return_value=None),patch('app.french_tutor_voice.Path.is_file',return_value=True),patch('app.french_tutor_voice.os.access',side_effect=lambda name,_:name=='/usr/local/bin/ffmpeg'):
            self.assertEqual(decoder_path(),'/usr/local/bin/ffmpeg')
            v=FrenchTutorVoice()
            self.assertTrue(v.capabilities()['microphone'])
            with patch('app.french_tutor_voice.subprocess.run',return_value=SimpleNamespace(returncode=0,stdout=b'0'*32000)) as run:
                audio=v.decode(b'fixture-recording')
            self.assertEqual(run.call_args.args[0][0],'/usr/local/bin/ffmpeg')
            with wave.open(io.BytesIO(audio)) as wav:self.assertEqual(wav.getnframes(),16000)
            self.assertEqual(os.environ['PATH'],minimal)

    def test_absent_decoder_remains_unavailable_without_starting_an_external_call(self):
        import os
        with patch.dict(os.environ,{'OPENAI_API_KEY':'synthetic-test'}),patch('app.french_tutor_voice.shutil.which',return_value=None),patch('app.french_tutor_voice.Path.is_file',return_value=False):
            voice=FrenchTutorVoice()
            self.assertFalse(voice.capabilities()['microphone'])
            with self.assertRaises(TutorError):voice.decode(b'fixture')


if __name__ == '__main__':
    unittest.main()
