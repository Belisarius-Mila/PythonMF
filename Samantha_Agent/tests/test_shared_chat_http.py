from __future__ import annotations
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import tempfile
import threading
import unittest
from unittest.mock import patch

from app import cockpit
from app.shared_chat import LibrarianChat
from scripts.cockpit_quality_gate import node_binary
from tests.test_shared_chat import fixture_hub, ChatModel


class SharedChatHTTPTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)/'shared';self.tasks=[];ChatModel.instances=[];ChatModel.fail_send=False
        self.service=LibrarianChat(self.root,hub_factory=fixture_hub,launcher=self.tasks.append)
        from app.shared_chat_library import LibraryReader
        from tests.test_shared_chat_library import library_fixture
        self.library_items=library_fixture(self.root.parent/'library')
        self.service.library_reader=LibraryReader(self.root.parent/'library')
        patched=patch('app.cockpit_shared_chat.LIBRARIAN_CHAT',self.service);patched.start();self.addCleanup(patched.stop)
        self.server=ThreadingHTTPServer(('127.0.0.1',0),cockpit.CockpitServer().make_handler())
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start();self.addCleanup(self.stop)
        self.url=f'http://127.0.0.1:{self.server.server_port}'
        event_patch=patch('app.cockpit.log_cockpit_http_event')
        self.event_logger=event_patch.start();self.addCleanup(event_patch.stop)

    def stop(self):
        self.server.shutdown();self.server.server_close();self.thread.join(timeout=3)

    def request(self,path='/api/librarian/action',body=None,token='',editor='http-editor-001',origin=None):
        conn=HTTPConnection('127.0.0.1',self.server.server_port,timeout=5)
        headers={'X-Samantha-Client':token,'X-Samantha-Editor':editor}
        if body is not None:headers.update({'Content-Type':'application/json','Origin':origin or self.url})
        conn.request('POST' if body is not None else 'GET',path,body=json.dumps(body) if body is not None else None,headers=headers)
        response=conn.getresponse();data=response.read().decode();status=response.status;conn.close();return status,data

    def create(self):
        status,body=self.request(body={'action':'create','request_id':'http-create-request','editor_id':'http-editor-001'})
        self.assertEqual(status,200);return json.loads(body)

    def test_retired_chat_is_absent_and_cannot_reach_the_librarian(self):
        main = self.request('/')[1]
        self.assertNotIn('href="/samantha/"', main)
        self.assertIn('id="libraryLibrarianPanel"', main)
        self.assertIn('/samantha/librarian/', main)
        self.assertIn('id="humanAdamOpenBtn"', main)
        self.assertIn('id="localAdamOpenBtn"', main)
        self.assertIn('href="/samantha-mail"', main)
        with patch.object(self.service, 'execute', side_effect=AssertionError('unexpected call')) as execute:
            for path in ('/samantha', '/samantha/', '/api/samantha-chat/state', '/api/samantha-chat/library/item'):
                with self.subTest(path=path):
                    self.assertEqual(self.request(path)[0], 404)
            self.assertEqual(self.request('/api/samantha-chat/action', body={
                'action': 'create', 'editor_id': 'http-editor-001', 'request_id': 'create-old-room'})[0], 404)
            execute.assert_not_called()
        self.assertNotIn('/api/samantha-chat/action', [row['path'] for row in cockpit.COCKPIT_POST_ACTIONS])
        self.assertFalse(self.service._read()['rooms'])
        self.assertEqual(self.tasks, [])

    def test_librarian_page_is_inert_and_rejects_pairing_and_retired_writes(self):
        status,body = self.request('/samantha/librarian/')
        self.assertEqual(status, 200)
        for present in ('class="librarian-view"', 'data-librarian-epoch=', 'id="newLibraryChat"',
                        'id="bookScope"', 'id="enrichBooks"', 'id="recipeSave"', 'Uložit do receptů', '/api/librarian/action'):
            self.assertIn(present, body)
        for retired in ('Připojit telefon','library_save','pairCode','savePanel','/api/samantha-chat/',
                        'samantha-only','libraryVisitSave','Otázka pro Samanthu'):
            self.assertNotIn(retired, body)
        self.assertTrue(json.loads(self.request('/api/librarian/state')[1])['needs_setup'])
        self.assertFalse(self.root.exists())
        self.assertEqual(self.request('/api/librarian/state?client_token=secret')[0],400)
        host = self.create()
        for action in ('pair','join','library_save_confirm','library_visit_state','library_search'):
            with self.subTest(action=action):
                self.assertEqual(self.request(body={'action': action, 'editor_id': 'http-editor-001',
                                                   'client_token': host['client_token']})[0], 400)
        self.assertEqual(self.tasks, [])

    def test_foreign_origin_cannot_create_a_librarian_session(self):
        status,_=self.request(body={'action':'create','request_id':'bad-origin-request','editor_id':'http-editor-001'},origin='https://other.invalid')
        self.assertEqual(status,403);self.assertFalse(self.root.exists())
        self.assertEqual(self.event_logger.call_args.kwargs['event'],'origin_forbidden')

    def test_invalid_device_cannot_read_private_messages(self):
        host=self.create()
        status,body=self.request('/api/librarian/state',token='0'*64)
        self.assertEqual(status,400);self.assertNotIn(host['client_token'],body)
        self.assertNotIn('thread_id',body)

    def test_librarian_restart_has_new_epoch_and_cannot_reopen_old_room(self):
        rooms=[LibrarianChat(self.root.parent/name,hub_factory=fixture_hub) for name in ('librarian-one','librarian-two')]
        payload={'action':'create','request_id':'librarian-room-new','editor_id':'http-editor-001'}
        with patch('app.cockpit_shared_chat.LIBRARIAN_CHAT',rooms[0]), patch('app.cockpit_shared_chat._LIBRARIAN_EPOCH','first'):
            status,body=self.request(body=payload)
            self.assertEqual(status,200)
            old=json.loads(body)
            self.assertIn('data-librarian-epoch="first"',self.request('/samantha/librarian/')[1])
            self.assertFalse((rooms[0].root/'rooms.json').exists())
        with patch('app.cockpit_shared_chat.LIBRARIAN_CHAT',rooms[1]), patch('app.cockpit_shared_chat._LIBRARIAN_EPOCH','second'):
            status,body=self.request('/api/librarian/state',token=old['client_token'])
            self.assertEqual(status,400)
            self.assertEqual(json.loads(body)['librarian_epoch'],'second')
            status,body=self.request(body=payload)
            self.assertEqual(status,200)
            new=json.loads(body)
            self.assertNotEqual(new['room_id'],old['room_id'])
            self.assertEqual(new['messages'],[])
            self.assertEqual(new['library'],{})

    def test_concurrent_duplicate_send_submits_only_one_model_job(self):
        host=self.create();token=host['client_token'];editor='http-editor-001'
        state=self.service.execute({'action':'claim','client_token':token,'editor_id':editor,'expected_revision':0,'takeover':True})
        state=self.service.execute({'action':'draft','client_token':token,'editor_id':editor,'expected_revision':state['draft']['revision'],'text':'Souběžná otázka'})
        payload={'action':'send','role':'librarian','scope':'home','client_token':token,'editor_id':editor,'expected_revision':state['draft']['revision'],'client_message_id':state['draft']['client_message_id']}
        with ThreadPoolExecutor(max_workers=2) as pool:responses=list(pool.map(lambda _:self.request(body=payload),range(2)))
        self.assertEqual([r[0] for r in responses],[200,200]);self.assertEqual(len(self.tasks),1)
        self.tasks.pop()();self.assertEqual(sum(c.sent for c in ChatModel.instances),1)

    def test_librarian_send_preserves_role_and_reuses_authenticated_chat_turn(self):
        host = self.create()
        token, editor = host['client_token'], 'http-editor-001'
        self.assertIn('id="libraryLibrarianPanel"', self.request('/')[1])
        self.assertEqual(self.request('/samantha/librarian/')[0], 200)
        state = self.service.execute({'action': 'claim', 'client_token': token, 'editor_id': editor,
                                      'expected_revision': 0, 'takeover': True})
        state = self.service.execute({'action': 'draft', 'client_token': token, 'editor_id': editor,
                                      'expected_revision': state['draft']['revision'], 'text': 'Knihy o Rakousku'})
        payload = {'action': 'send', 'client_token': token, 'editor_id': editor, 'role': 'librarian', 'scope': 'home',
                   'expected_revision': state['draft']['revision'], 'client_message_id': state['draft']['client_message_id']}
        self.assertEqual(self.request(body={**payload, 'role': 'admin'})[0], 400)
        self.assertEqual(self.request(body={**payload, 'role': ''})[0], 400)
        self.assertEqual(self.tasks, [])
        with patch('app.librarian.public_plan', side_effect=AssertionError('network')):
            self.assertEqual(self.request(body=payload)[0], 200)
            self.assertEqual(self.request(body=payload)[0], 200)
            self.assertEqual(len(self.tasks), 1)
            self.tasks.pop()()
        completed = self.service.status(token, editor)
        self.assertEqual(completed['submission']['status'], 'completed')
        self.assertEqual(completed['library']['librarian']['web_status'], 'disabled')
        self.assertEqual(len(completed['library']['items']), 1)
        self.assertEqual(sum(client.sent for client in ChatModel.instances), 1)

    def test_native_browser_timer_receivers_and_debounce(self):
        result=subprocess.run([node_binary(),str(Path(__file__).with_name('shared_chat_browser_timers.test.cjs'))],
            capture_output=True,text=True,timeout=15,check=False)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        self.assertIn('PASS: native browser timer receiver',result.stdout)

    def test_responsive_composer_timers_focus_and_background_recovery(self):
        result=subprocess.run([node_binary(),'--test',str(Path(__file__).with_name('shared_chat_responsiveness.test.cjs'))],
            capture_output=True,text=True,timeout=20,check=False)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        self.assertIn('fail 0',result.stdout)

    def test_real_librarian_frontend_reconnect_conflict_and_lost_response(self):
        self.service.launcher=lambda fn:fn()
        result=subprocess.run([node_binary(),str(Path(__file__).with_name('shared_chat_frontend.test.cjs')),self.url],
            capture_output=True,text=True,timeout=30,check=False)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        self.assertEqual(sum(c.sent for c in ChatModel.instances),2)

    def test_library_reader_is_authenticated_scoped_paged_and_does_not_start_a_turn(self):
        host=self.create();token=host['client_token'];editor='http-editor-001'
        from app.work_repository import RepositoryMutation
        study=self.library_items[-1]['id']
        def select_study(doc):
            doc['rooms'][host['room_id']]['library'] = {'revision': 1, 'items': [{'id': study}]}
            return RepositoryMutation(doc)
        self.service.repo.transact(select_study)
        other = self.service.execute({'action':'create', 'editor_id':editor, 'request_id':'another-session'})
        url='/api/librarian/library/item?id='+study
        self.assertEqual(self.request(url,token=other['client_token'])[0],400)
        request = {'action':'library_open', 'item_id':study, 'client_token':token,
                   'editor_id':editor, 'expected_library_revision':1}
        status, body = self.request(body=request)
        self.assertEqual(status,200)
        self.assertEqual(json.loads(body)['library']['selected_id'],study)
        self.assertEqual(self.request(body=request)[0],400)
        code,body=self.request(url,token=token);self.assertEqual(code,200)
        first=json.loads(body);self.assertTrue(first['more']);self.assertEqual(first['offset'],0)
        code,body=self.request(url+'&offset='+str(first['next_offset'])+'&sha256='+first['sha256'],token=token)
        self.assertEqual(code,200);self.assertEqual(json.loads(body)['offset'],first['next_offset'])
        self.assertEqual(self.request(url)[0],400)
        self.assertEqual(self.request(url+'&offset=20000',token=token)[0],400)
        self.assertEqual(self.request(url+'&root=/private',token=token)[0],400)
        self.assertEqual(self.request('/api/librarian/library/item?id='+self.library_items[0]['id'],token=token)[0],400)
        self.assertEqual(self.tasks,[]);self.assertEqual(ChatModel.instances,[])

    def test_library_frontend_stale_reads_source_links_and_paging(self):
        result=subprocess.run([node_binary(),'--test',str(Path(__file__).with_name('shared_chat_library.test.cjs'))],
            capture_output=True,text=True,timeout=15,check=False)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)


if __name__=='__main__':unittest.main()
