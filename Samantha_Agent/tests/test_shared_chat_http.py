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
from app.shared_chat import SharedChat
from scripts.cockpit_quality_gate import node_binary
from tests.test_shared_chat import fixture_hub, ChatModel


class SharedChatHTTPTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)/'shared';self.tasks=[];ChatModel.instances=[];ChatModel.fail_send=False
        self.service=SharedChat(self.root,hub_factory=fixture_hub,launcher=self.tasks.append)
        from app.shared_chat_library import LibraryReader
        from tests.test_shared_chat_library import library_fixture
        self.library_items=library_fixture(self.root.parent/'library')
        self.service.library_reader=LibraryReader(self.root.parent/'library')
        patched=patch('app.cockpit_shared_chat.CHAT',self.service);patched.start();self.addCleanup(patched.stop)
        self.server=ThreadingHTTPServer(('127.0.0.1',0),cockpit.CockpitServer().make_handler())
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start();self.addCleanup(self.stop)
        self.url=f'http://127.0.0.1:{self.server.server_port}'
        event_patch=patch('app.cockpit.log_cockpit_http_event')
        self.event_logger=event_patch.start();self.addCleanup(event_patch.stop)

    def stop(self):
        self.server.shutdown();self.server.server_close();self.thread.join(timeout=3)

    def request(self,path='/api/samantha-chat/action',body=None,token='',editor='http-editor-001',origin=None,surface=''):
        conn=HTTPConnection('127.0.0.1',self.server.server_port,timeout=5)
        headers={'X-Samantha-Client':token,'X-Samantha-Editor':editor}
        if surface:headers['X-Samantha-Surface']=surface
        if body is not None:headers.update({'Content-Type':'application/json','Origin':origin or self.url})
        conn.request('POST' if body is not None else 'GET',path,body=json.dumps(body) if body is not None else None,headers=headers)
        response=conn.getresponse();data=response.read().decode();status=response.status;conn.close();return status,data

    def create(self):
        status,body=self.request(body={'action':'create','name':'Mint','request_id':'http-create-request','editor_id':'http-editor-001'})
        self.assertEqual(status,200);return json.loads(body)

    def test_page_and_unpaired_get_are_inert_and_device_tokens_are_not_in_urls(self):
        status,body=self.request('/samantha/');self.assertEqual(status,200);self.assertIn('Připojit telefon',body)
        status,body=self.request('/api/samantha-chat/state');self.assertTrue(json.loads(body)['needs_setup'])
        self.assertFalse(self.root.exists());self.assertEqual(self.tasks,[])
        self.assertEqual(self.request('/api/samantha-chat/state?client_token=secret')[0],400)

    def test_foreign_origin_cannot_create_or_pair_devices(self):
        status,_=self.request(body={'action':'create','name':'Mint','request_id':'bad-origin-request','editor_id':'http-editor-001'},origin='https://other.invalid')
        self.assertEqual(status,403);self.assertFalse(self.root.exists())
        self.assertEqual(self.event_logger.call_args.kwargs['event'],'origin_forbidden')

    def test_invalid_device_cannot_read_private_messages(self):
        host=self.create()
        status,body=self.request('/api/samantha-chat/state',token='0'*64)
        self.assertEqual(status,400);self.assertNotIn(host['client_token'],body)
        self.assertNotIn('thread_id',body)

    def test_librarian_restart_has_new_epoch_and_cannot_reopen_old_room(self):
        host=self.create()
        rooms=[SharedChat(self.root.parent/name,hub_factory=fixture_hub,ephemeral=True) for name in ('librarian-one','librarian-two')]
        payload={'action':'create','name':'Knihovník','request_id':'librarian-room-new','editor_id':'http-editor-001'}
        with patch('app.cockpit_shared_chat.LIBRARIAN_CHAT',rooms[0]), patch('app.cockpit_shared_chat._LIBRARIAN_EPOCH','first'):
            status,body=self.request(body=payload,surface='librarian')
            self.assertEqual(status,200)
            old=json.loads(body)
            self.assertIn('data-librarian-epoch="first"',self.request('/samantha/librarian/')[1])
            self.assertFalse((rooms[0].root/'rooms.json').exists())
            rooms[0].library_reader = self.service.library_reader
            status, body = self.request(body={'action':'library_search','query':'Rakousko',
                'client_token':old['client_token'],'editor_id':'http-editor-001','expected_library_revision':0},surface='librarian')
            self.assertEqual(status,200)
            self.assertTrue(json.loads(body)['library']['items'])
        with patch('app.cockpit_shared_chat.LIBRARIAN_CHAT',rooms[1]), patch('app.cockpit_shared_chat._LIBRARIAN_EPOCH','second'):
            status,body=self.request('/api/samantha-chat/state',token=old['client_token'],surface='librarian')
            self.assertEqual(status,400)
            self.assertEqual(json.loads(body)['librarian_epoch'],'second')
            status,body=self.request(body=payload,surface='librarian')
            self.assertEqual(status,200)
            new=json.loads(body)
            self.assertNotEqual(new['room_id'],old['room_id'])
            self.assertEqual(new['messages'],[])
            self.assertEqual(new['library'],{})
            self.assertEqual(self.request('/api/samantha-chat/state',token=host['client_token'])[0],200)

    def test_concurrent_duplicate_send_submits_only_one_model_job(self):
        host=self.create();token=host['client_token'];editor='http-editor-001'
        state=self.service.execute({'action':'claim','client_token':token,'editor_id':editor,'expected_revision':0,'takeover':True})
        state=self.service.execute({'action':'draft','client_token':token,'editor_id':editor,'expected_revision':state['draft']['revision'],'text':'Souběžná otázka'})
        payload={'action':'send','client_token':token,'editor_id':editor,'expected_revision':state['draft']['revision'],'client_message_id':state['draft']['client_message_id']}
        with ThreadPoolExecutor(max_workers=2) as pool:responses=list(pool.map(lambda _:self.request(body=payload),range(2)))
        self.assertEqual([r[0] for r in responses],[200,200]);self.assertEqual(len(self.tasks),1)
        self.tasks.pop()();self.assertEqual(sum(c.sent for c in ChatModel.instances),1)

    def test_librarian_send_preserves_role_and_reuses_authenticated_chat_turn(self):
        host = self.create()
        token, editor = host['client_token'], 'http-editor-001'
        self.assertIn('id="libraryLibrarianPanel"', self.request('/')[1])
        self.assertEqual(self.request('/samantha/librarian/')[0], 200)
        self.assertNotIn('id="librarianSend"', self.request('/samantha/')[1])
        state = self.service.execute({'action': 'claim', 'client_token': token, 'editor_id': editor,
                                      'expected_revision': 0, 'takeover': True})
        state = self.service.execute({'action': 'draft', 'client_token': token, 'editor_id': editor,
                                      'expected_revision': state['draft']['revision'], 'text': 'Knihy o Rakousku'})
        payload = {'action': 'send', 'client_token': token, 'editor_id': editor, 'role': 'librarian',
                   'expected_revision': state['draft']['revision'], 'client_message_id': state['draft']['client_message_id']}
        self.assertEqual(self.request(body={**payload, 'role': 'admin'})[0], 400)
        with patch('app.shared_chat_library.search_public_books', return_value=[]):
            self.assertEqual(self.request(body=payload)[0], 200)
            self.assertEqual(self.request(body=payload)[0], 200)
            self.assertEqual(len(self.tasks), 1)
            self.tasks.pop()()
        completed = self.service.status(token, editor)
        self.assertEqual(completed['submission']['role'], 'librarian')
        self.assertEqual(completed['submission']['status'], 'completed')
        self.assertEqual(completed['library']['librarian']['web_status'], 'empty')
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

    def test_real_frontend_two_clients_reconnect_conflict_and_lost_response(self):
        self.service.launcher=lambda fn:fn()
        result=subprocess.run([node_binary(),str(Path(__file__).with_name('shared_chat_frontend.test.cjs')),self.url],
            capture_output=True,text=True,timeout=30,check=False)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        self.assertEqual(sum(c.sent for c in ChatModel.instances),2)

    def test_library_reader_is_authenticated_scoped_paged_and_does_not_start_a_turn(self):
        host=self.create();token=host['client_token'];editor='http-editor-001'
        found=self.service.execute({'action':'library_search','client_token':token,'editor_id':editor,
            'expected_library_revision':0,'query':'studie'})
        study=self.library_items[-1]['id'];url='/api/samantha-chat/library/item?id='+study
        code,body=self.request(url,token=token);self.assertEqual(code,200)
        first=json.loads(body);self.assertTrue(first['more']);self.assertEqual(first['offset'],0)
        code,body=self.request(url+'&offset='+str(first['next_offset'])+'&sha256='+first['sha256'],token=token)
        self.assertEqual(code,200);self.assertEqual(json.loads(body)['offset'],first['next_offset'])
        self.assertEqual(self.request(url)[0],400)
        self.assertEqual(self.request(url+'&offset=20000',token=token)[0],400)
        self.assertEqual(self.request(url+'&root=/private',token=token)[0],400)
        self.assertEqual(self.request('/api/samantha-chat/library/item?id='+self.library_items[0]['id'],token=token)[0],400)
        self.assertEqual(self.tasks,[]);self.assertEqual(ChatModel.instances,[])

    def test_library_frontend_stale_reads_source_links_and_paging(self):
        result=subprocess.run([node_binary(),'--test',str(Path(__file__).with_name('shared_chat_library.test.cjs'))],
            capture_output=True,text=True,timeout=15,check=False)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)


if __name__=='__main__':unittest.main()
