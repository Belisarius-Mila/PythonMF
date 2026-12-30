from __future__ import annotations
from dataclasses import replace
import json
from pathlib import Path
import tempfile
import unittest
from uuid import uuid4
from unittest.mock import Mock

from app.shared_chat import LibrarianChat, ChatError
from app.shared_chat_library import LibraryReader
from app.communication.session_hub import CanonicalSessionHub
from tests.test_communication_session_hub import FakeClient


class ChatModel(FakeClient):
    instances = []
    def send_text(self, **kwargs):
        receipt = super().send_text(**kwargs)
        answer = dict(answer='Hotovo', home=[1], public=[], articles_requested=False, supplements=[])
        return replace(receipt, answer=json.dumps(answer))

    def start_thread(self, **kwargs):
        self.started_kwargs = kwargs
        return uuid4().hex


def fixture_hub(root):
    return CanonicalSessionHub(state_path=root/'session.json', workspace=root/'workspace',
        client_factory=ChatModel, developer_instructions='synthetic conversation',
        sandbox='read-only', sandbox_policy={'type':'readOnly','networkAccess':False},
        approval_policy='never', ephemeral_thread=True, reasoning_effort='high', model='fixture-model')


class LibrarianChatTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)/'chat';self.now=1000
        self.tasks=[];ChatModel.instances=[];ChatModel.fail_send=False
        self.service=LibrarianChat(self.root,hub_factory=fixture_hub,launcher=self.tasks.append,
                                   clock=lambda:self.now,library_reader=LibraryReader(self.root.parent/'library'))
        self.host=self.action('create',request_id='create-request-001')
        self.token=self.host['client_token'];self.editor='book-editor-001'

    def action(self, action, token=None, editor='book-editor-001', **payload):
        return self.service.execute({'action':action,'editor_id':editor,
            **({'client_token':token} if token else {}),**payload})

    def draft(self, text='Otázka pro Knihovníka', token=None, editor=None):
        token=token or self.token;editor=editor or self.editor
        state=self.service.status(token,editor)
        state=self.action('claim',token,editor,expected_revision=state['draft']['revision'],takeover=True)
        return self.action('draft',token,editor,expected_revision=state['draft']['revision'],text=text)

    def test_drafts_only_live_in_this_process_and_never_start_a_model(self):
        self.draft()
        self.assertEqual(self.service.status(self.token,self.editor)['draft']['text'],'Otázka pro Knihovníka')
        self.assertEqual(self.tasks,[])
        self.assertEqual(ChatModel.instances,[])
        self.assertFalse(self.root.exists())

    def test_registration_response_can_be_recovered_with_same_request(self):
        duplicate=self.action('create',request_id='create-request-001')
        self.assertEqual(duplicate['client_token'],self.token)
        self.assertEqual(len(self.service._read()['rooms']),1)

    def test_general_chat_actions_are_not_available_in_the_librarian(self):
        before = self.service._read()
        for action in ('join','pair','library_save_prepare','library_save_confirm','library_save_verify',
                       'library_visit_state','library_search','send'):
            with self.subTest(action=action), self.assertRaises(ChatError):
                self.action(action, self.token)
        self.assertEqual(before, self.service._read())
        self.assertFalse({'pair_code','pair_expires_at','host','library_save'} & self.host.keys())
        self.assertEqual(self.tasks, [])

    def test_other_room_and_invalid_device_cannot_read_or_edit_conversation(self):
        self.draft('Soukromá syntetická otázka')
        other=self.action('create',request_id='create-another-001')
        self.assertNotEqual(other['room_id'],self.host['room_id'])
        self.assertEqual(other['draft']['text'],'')
        with self.assertRaises(ChatError):self.service.status('0'*64,self.editor)
        with self.assertRaises(ChatError):self.action('draft','0'*64,expected_revision=0,text='overwrite')

    def test_stale_tab_cannot_overwrite_a_newer_edit(self):
        token=self.token;editor='other-editor-001'
        original=self.draft('Nadiktovaný text',token,editor)
        self.draft('Ručně opravený text')
        with self.assertRaises(ChatError):self.action('draft',token,editor,expected_revision=original['draft']['revision'],text='Opožděný diktát')
        self.assertEqual(self.service.status(token,editor)['draft']['text'],'Ručně opravený text')

    def test_lease_expiry_does_not_discard_text(self):
        before=self.draft();self.now+=121
        state=self.service.status(self.token,self.editor);self.assertFalse(state['draft']['can_edit'])
        self.assertEqual(state['draft']['text'],before['draft']['text'])
        with self.assertRaises(ChatError):self.action('draft',self.token,expected_revision=state['draft']['revision'],text='Late')

    def test_next_draft_survives_previous_question_finishing(self):
        token=self.token;editor='other-editor-001'
        state=self.draft('First draft',token,editor)
        sent=self.action('send',self.token,role='librarian',scope='home',expected_revision=state['draft']['revision'],client_message_id=state['draft']['client_message_id'])
        self.assertFalse(sent['draft']['can_edit'])
        state=self.service.status(token,editor)
        self.assertTrue(state['draft']['is_writer']);self.assertTrue(state['draft']['can_edit'])
        state=self.action('draft',token,editor,expected_revision=state['draft']['revision'],text='Next draft')
        self.tasks.pop()()
        state=self.service.status(token,editor)
        self.assertEqual(state['draft']['text'],'Next draft')
        self.assertEqual(state['messages'][0]['user_text'],'First draft')
        self.assertTrue(state['draft']['can_edit'])
        self.assertEqual(ChatModel.instances[0].sent,1)

    def test_active_writer_renewal_never_takes_over_another_tab(self):
        token=self.token;editor='other-editor-001'
        state=self.draft('First draft',token,editor)
        self.now+=60
        state=self.service.status(token,editor)
        self.assertEqual(state['draft']['lease_remaining_ms'],60000)
        renewed=self.action('claim',token,editor,expected_revision=state['draft']['revision'],takeover=False)
        self.assertEqual(renewed['draft']['lease_remaining_ms'],120000)
        self.now+=70
        self.assertTrue(self.service.status(token,editor)['draft']['can_edit'])
        self.draft('Newer edit')
        foreign=self.service.status(token,editor)
        self.assertFalse(foreign['draft']['is_writer'])
        before=self.service._read()
        with self.assertRaises(ChatError):
            self.action('claim',token,editor,expected_revision=foreign['draft']['revision'],takeover=False)
        self.assertEqual(before,self.service._read())
        self.assertEqual(self.service.status(token,editor)['draft']['text'],'Newer edit')

    def test_duplicate_send_and_restarting_do_not_replay_a_turn(self):
        draft = self.draft()['draft']
        params = dict(role='librarian', scope='home', expected_revision=draft['revision'],
                      client_message_id=draft['client_message_id'])
        self.action('send', self.token, **params)
        self.action('send', self.token, **params)
        self.assertEqual(len(self.tasks), 1)
        self.tasks.pop()()
        again = self.action('send', self.token, **params)
        self.assertEqual(again['messages'][0]['answer'], 'Hotovo')
        self.assertFalse(again['busy'])
        self.assertFalse(list(self.root.rglob('*.json')))
        restarted = LibrarianChat(self.root, hub_factory=Mock(side_effect=AssertionError('no retry')))
        with self.assertRaises(ChatError):
            restarted.status(self.token, self.editor)
        with self.assertRaises(ChatError):
            restarted.execute(dict(action='send', client_token=self.token, editor_id=self.editor, **params))
        self.assertEqual(ChatModel.instances[0].sent, 1)
        self.assertEqual(self.tasks, [])

    def test_provider_error_is_redacted_and_cannot_be_resent(self):
        ChatModel.fail_send=True
        state=self.draft();payload={'role':'librarian','scope':'home','expected_revision':state['draft']['revision'],'client_message_id':state['draft']['client_message_id']}
        self.action('send',self.token,**payload);self.tasks.pop()()
        result=self.action('send',self.token,**payload)
        self.assertEqual(result['submission']['status'],'delivery_unknown');self.assertEqual(ChatModel.instances[0].sent,1)
        self.assertNotIn('ambiguous',json.dumps(result))

    def test_failed_preflight_restores_draft_without_any_model_turn(self):
        self.service.hub_factory=Mock(side_effect=ValueError('PRIVATE provider credential'))
        state=self.draft();self.action('send',self.token,role='librarian',scope='home',expected_revision=state['draft']['revision'],client_message_id=state['draft']['client_message_id']);self.tasks.pop()()
        state=self.service.status(self.token,self.editor)
        self.assertEqual(state['submission']['status'],'not_sent');self.assertEqual(state['draft']['text'],'Otázka pro Knihovníka')
        self.assertNotIn('PRIVATE',json.dumps(state));self.assertEqual(ChatModel.instances,[])

    def test_unsupported_actions_or_payload_paths_do_not_mutate_any_state(self):
        before=self.service._read()
        for payload in ({'action':'delete','editor_id':self.editor},
                        {'action':'claim','editor_id':self.editor,'client_token':self.token,'root':'/other'}):
            with self.assertRaises(ChatError):self.service.execute(payload)
        self.assertEqual(before,self.service._read())


if __name__=='__main__':unittest.main()
