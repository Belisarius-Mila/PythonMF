import http.client
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
from types import SimpleNamespace
from urllib.parse import urlparse

from PIL import Image
from app import cockpit
from app.personal_connector import PersonalConnector
from app.cockpit_personal_connector import connector_post_route


class PersonalConnectorHttpTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name).resolve()
        self.photos = self.base / 'photos'
        self.photos.mkdir()
        self.connector = PersonalConnector(self.base / 'private')
        patched = patch('app.cockpit_personal_connector.service', return_value=self.connector)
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

    def call(self, path, body=None, origin='same', extra_headers=None):
        connection = http.client.HTTPConnection('127.0.0.1', self.server.server_port)
        headers = {'Content-Type': 'application/json'}
        if origin is not None:
            headers['Origin'] = 'http://' + self.host if origin == 'same' else origin
        headers.update(extra_headers or {})
        connection.request('GET' if body is None else 'POST', path, body=None if body is None else json.dumps(body), headers=headers)
        response = connection.getresponse()
        result = response.status, dict(response.getheaders()), response.read()
        connection.close()
        return result

    def test_send_permissions_are_local_off_by_default_replay_safe_and_revocable(self):
        from uuid import uuid4
        self.enable_connector()
        base='/api/personal-connector/'
        state=lambda:json.loads(self.call(base+'whatsapp/state')[2])['send_policy']
        self.assertFalse(state()['enabled'])
        body={'request_id':str(uuid4()),'action':'wa_master','confirmed':True,'enabled':True}
        for origin in (None,'https://other.invalid'):
            self.assertEqual(self.call(base+'control',body,origin=origin)[0],403)
        self.assertEqual(self.call(base+'control',body,extra_headers={'X-Forwarded-For':'127.0.0.1'})[0],403)
        self.assertEqual(self.call(base+'control',{**body,'confirmed':False})[0],400)
        self.assertFalse(state()['enabled'])
        self.assertEqual(self.call(base+'control',body)[0],200)
        self.assertTrue(state()['enabled'])
        off={**body,'request_id':str(uuid4()),'enabled':False}
        self.assertEqual(self.call(base+'control',off)[0],200)
        self.assertEqual(self.call(base+'control',body)[0],200)
        self.assertFalse(state()['enabled'])

    def test_self_check_is_local_explicit_and_never_grants_sending(self):
        self.enable_connector()
        base='/api/personal-connector/'
        def state():
            return json.loads(self.call(base+'whatsapp/state')[2])['send_policy']
        before=state()
        body={'action':'wa_check_self','confirmed':True}
        with patch('app.personal_connector_send.NativeWhatsAppTransport.check_self',
                   return_value={'self_verified':True,'sends_performed':0}) as verify:
            for origin in (None,'https://other.invalid'):
                self.assertEqual(self.call(base+'control',body,origin=origin)[0],403)
            self.assertEqual(self.call(base+'control',body,extra_headers={'X-Forwarded-Host':self.host})[0],403)
            for extra in ({'confirmed':False},{'confirmed':1},{'phone':'+12025550124'},{'text':'test'},{'intent':'send_now'}):
                self.assertEqual(self.call(base+'control',{**body,**extra})[0],400)
            verify.assert_not_called()
            self.assertEqual(self.call(base+'control',body)[0],200)
            verify.assert_called_once_with()
            self.assertEqual(before,state())

    def test_status_and_ui_do_not_create_storage(self):
        code, headers, raw = self.call('/api/personal-connector/status')
        self.assertEqual(code, 200)
        self.assertFalse(json.loads(raw)['enabled'])
        self.assertIn('no-store', headers['Cache-Control'])
        code, headers, raw = self.call('/personal-connector')
        self.assertEqual(code, 200)
        self.assertIn('Vypnout konektor'.encode(), raw)
        self.assertIn(b'textContent', raw)
        self.assertNotIn(b'innerHTML', raw)
        self.assertFalse(self.connector.private_root.exists())

    def test_diagnostics_are_local_only_not_cached_and_never_automatic(self):
        path='/api/personal-connector/control'
        data=dict(action='history_diagnostics',from_date='2023-01-01',to_date='2024-08-31')
        with patch('app.personal_connector_history.diagnose',return_value={'chats':[]}) as run:
            self.assertIn(b'historyCheck',self.call('/personal-connector')[2])
            for origin in (None,'https://example.test'):
                self.assertEqual(self.call(path,data,origin=origin)[0],403)
            self.assertEqual(self.call(path,data,extra_headers={'X-Forwarded-For':'127.0.0.1'})[0],403)
            run.assert_not_called()
            code,headers,body=self.call(path,data)
            self.assertEqual((code,json.loads(body)),(200,{'chats':[]}))
            self.assertIn('no-store',headers['Cache-Control'])
            run.assert_called_once_with(self.connector,data)

    def test_archive_controls_are_loopback_only(self):
        with patch('app.personal_connector_archive.archive_control',return_value={'indexed':1}) as run:
            for action in ('archive_plan','archive_import','archive_analyze'):
                data=dict(action=action)
                for kwargs in ({'origin':None},{'origin':'https://example.test'},
                               {'extra_headers':{'X-Forwarded-For':'127.0.0.1'}}):
                    self.assertEqual(self.call('/api/personal-connector/control',data,**kwargs)[0],403)
                run.assert_not_called()
                self.assertEqual(self.call('/api/personal-connector/control',data)[0],200)
                run.assert_called_once_with(self.connector,data)
                run.reset_mock()

    def test_configure_enable_list_and_kill_switch(self):
        Image.new('RGB', (12, 12)).save(self.photos / 'sample.jpg')
        for action, extra in [('configure', {'root': str(self.photos)}), ('enable', {})]:
            code, _, raw = self.call('/api/personal-connector/control', {'action': action, 'confirmed': True, **extra})
            self.assertEqual(code, 200, raw)
        code, _, raw = self.call('/api/personal-connector/photos', {'directory_id': 'documents', 'limit': 3})
        self.assertEqual(code, 200, raw)
        self.assertEqual(json.loads(raw)['files'][0]['name'], 'sample.jpg')
        self.call('/api/personal-connector/control', {'action': 'disable', 'confirmed': True})
        code, _, raw = self.call('/api/personal-connector/photos', {})
        self.assertEqual(code, 400)
        self.assertEqual(json.loads(raw)['error'], 'FORBIDDEN')

    def test_downloads_require_same_origin_local_grant(self):
        self.enable_connector()
        folder = self.base / 'Downloads'
        folder.mkdir()
        Image.new('RGB',(12,12)).save(folder/'fixture.png')
        control = '/api/personal-connector/control'
        grant = {'action':'enable_downloads','confirmed':True}
        with patch.object(Path,'home',return_value=self.base):
            for kwargs in ({'origin':None},{'origin':'https://example.test'},{'extra_headers':{'X-Forwarded-For':'127.0.0.1'}}):
                self.assertEqual(self.call(control,grant,**kwargs)[0],403)
            self.assertFalse(self.connector.status()['downloads_enabled'])
            code,_,raw = self.call(control,grant)
            self.assertEqual(code,200,raw)
            self.assertTrue(json.loads(raw)['downloads_enabled'])
            self.assertNotIn(str(folder).encode(),raw)
            code,_,raw = self.call('/api/personal-connector/photos',{'directory_id':'downloads','limit':1})
            self.assertEqual(code,200,raw)
            self.assertEqual(json.loads(raw)['files'][0]['name'],'fixture.png')

    def test_missing_and_foreign_origin_never_grants_permissions(self):
        for origin in (None, 'https://evil.example'):
            code, _, raw = self.call('/api/personal-connector/control', {'action': 'configure', 'confirmed': True, 'root': str(self.photos)}, origin)
            self.assertEqual(code, 403, raw)
        self.assertFalse(self.connector.private_root.exists())

    def test_forwarded_header_and_remote_peer_cannot_configure(self):
        # Direct route boundary test complements the real HTTP loopback checks.
        sent = []
        handler = SimpleNamespace(client_address=('192.0.2.5', 123), headers={'Host': 'localhost:8765', 'Origin': 'http://localhost:8765', 'X-Forwarded-For': '127.0.0.1'})
        with patch('app.cockpit_personal_connector._send', side_effect=lambda *a, **k: sent.append((a, k))):
            connector_post_route(urlparse('/api/personal-connector/control'), handler, connector=self.connector)
        self.assertEqual(sent[0][0][2], 403)
        self.assertFalse(self.connector.private_root.exists())

    def test_strict_payload_no_path_read_or_shell(self):
        for payload in ({'path': '/etc/passwd'}, {'directory_id': 'documents', 'shell': 'ls'}, {'limit': True}):
            code, _, raw = self.call('/api/personal-connector/photos', payload)
            self.assertEqual(code, 400, raw)
        code, _, raw = self.call('/api/personal-connector/control', {'action': 'configure', 'root': str(self.photos)})
        self.assertEqual(code, 400)
        self.assertFalse(self.connector.private_root.exists())

    def test_query_is_rejected(self):
        code, _, _ = self.call('/api/personal-connector/control?root=/etc', {'action': 'disable', 'confirmed': True})
        self.assertEqual(code, 400)
        self.assertFalse(self.connector.private_root.exists())

    def enable_connector(self):
        for action, extra in [('configure',{'root':str(self.photos)}),('enable',{})]:
            code,_,raw=self.call('/api/personal-connector/control',{'action':action,'confirmed':True,**extra})
            self.assertEqual(code,200,raw)

    def wa_post(self,action,payload):
        return self.call('/api/personal-connector/whatsapp/'+action,payload)

    def pair_wa_contact(self):
        from uuid import uuid4
        code,_,raw=self.wa_post('contact',{'request_id':str(uuid4()),'confirmed':True,'alias':'Jana','display_name':'Test Jana','phone':'+12025550123'})
        self.assertEqual(code,200,raw)
        return json.loads(raw)

    def test_group_discovery_and_grant_are_local_only(self):
        self.enable_connector()
        path = '/api/personal-connector/control'
        commands = [{'action':'list_search_groups'},
                    {'action':'enable_group_search','selection':'test_selection','alias':'Example','confirmed':True},
                    {'action':'disable_group_search','group_id':'test_selection','confirmed':True}]
        commands.extend({'action':action,'grant_id':'test_selection','confirmed':True}
                        for action in ('enable_media_search','disable_media_search'))
        with patch('app.personal_connector_search.group_options',return_value={'groups':[]}) as options:
            for command in commands:
                for kwargs in ({'origin':None},{'origin':'https://example.test'},
                               {'extra_headers':{'X-Forwarded-For':'127.0.0.1'}}):
                    self.assertEqual(self.call(path,command,**kwargs)[0],403)
            options.assert_not_called()
            self.assertEqual(self.call(path,commands[0])[0],200)
            options.assert_called_once_with(self.connector)
            self.assertEqual(self.call(path,{**commands[1],'confirmed':False})[0],400)
            self.assertEqual(self.call(path,{**commands[1],'jid':'123@g.us'})[0],400)
            self.assertEqual(self.call(path,commands[2])[0],200)

    def test_media_permission_cannot_replace_or_outlive_contact_permission(self):
        from contextlib import nullcontext
        self.enable_connector()
        contact=self.pair_wa_contact()
        path='/api/personal-connector/control'
        grant={'action':'enable_search','contact_id':contact['contact_id'],'confirmed':True}
        media={'action':'enable_media_search','grant_id':contact['contact_id'],'confirmed':True}
        self.assertEqual(self.call(path,media)[0],400)
        with patch('app.personal_connector_search._history',
                   return_value=nullcontext((None, {'store':'fixture','chat':2}))):
            self.assertEqual(self.call(path,grant)[0],200)
        for args in ({'confirmed':False},{'path':'/tmp'},{'grant_id':'not_approved'}):
            self.assertEqual(self.call(path,{**media,**args})[0],400)
        self.assertEqual(self.call(path,media)[0],200)
        state=lambda:json.loads(self.call('/api/personal-connector/whatsapp/state')[2])
        self.assertEqual(state()['media_search'],[contact['contact_id']])
        self.assertNotIn('media_nonce',json.dumps(state()))
        self.assertEqual(self.call(path,{**grant,'action':'disable_search'})[0],200)
        self.assertEqual(state()['media_search'],[])

    def test_search_permission_requires_local_human_and_no_remote_grant(self):
        from contextlib import nullcontext
        self.enable_connector()
        contact = self.pair_wa_contact()
        body = {'action':'enable_search','confirmed':True,'contact_id':contact['contact_id']}
        path = '/api/personal-connector/control'
        with patch('app.personal_connector_search._history',
                   return_value=nullcontext((None, {'store':'fixture','chat':2}))) as history:
            for kwargs in ({'origin':None},{'origin':'https://example.test'},{'extra_headers':{'Forwarded':'for=127.0.0.1'}}):
                self.assertEqual(self.call(path,body,**kwargs)[0],403)
            for extra in ({'confirmed':False},{'store':'other'}):
                self.assertEqual(self.call(path,{**body,**extra})[0],400)
            history.assert_not_called()
            self.assertEqual(self.call(path,body)[0],200)
            history.assert_called_once_with('+12025550123')
        status = json.loads(self.call('/api/personal-connector/whatsapp/state')[2])
        self.assertEqual(status['search_contacts'],[contact['contact_id']])
        self.assertEqual(self.call(path,{**body,'action':'disable_search'})[0],200)
        self.assertEqual(json.loads(self.call('/api/personal-connector/whatsapp/state')[2])['search_contacts'],[])

    def test_whatsapp_status_is_read_only_and_honest(self):
        code,headers,raw=self.call('/api/personal-connector/whatsapp/state')
        self.assertEqual(code,200,raw)
        self.assertFalse(json.loads(raw)['automatic_sending'])
        self.assertFalse(json.loads(raw)['prepare_available'])
        self.assertFalse(self.connector.private_root.exists())

    def test_whatsapp_complete_preview_and_manual_handoff_without_send(self):
        from uuid import uuid4
        self.enable_connector()
        Image.new('RGB',(16,16),'red').save(self.photos/'sample.jpg')
        code,_,raw=self.call('/api/personal-connector/photos',{'limit':3})
        file_id=json.loads(raw)['files'][0]['file_id']
        contact=self.pair_wa_contact()
        rid=str(uuid4())
        code,_,raw=self.wa_post('prepare',{'contact_id':contact['contact_id'],'text':'Bonjour\nExact','file_ids':[file_id],'request_id':rid})
        self.assertEqual(code,200,raw);draft=json.loads(raw)
        code,headers,raw=self.call('/api/personal-connector/whatsapp/drafts/'+draft['draft_id'])
        self.assertEqual(code,200,raw);preview=json.loads(raw)
        self.assertEqual(preview['text'],'Bonjour\nExact')
        self.assertEqual(preview['recipient']['phone'],'+12025550123')
        self.assertIn('no-store',headers['Cache-Control'])
        code,_,raw=self.wa_post('confirm',{'request_id':str(uuid4()),'confirmed':True,'draft_id':draft['draft_id'],'digest':draft['digest']})
        self.assertEqual(code,200,raw);handoff=json.loads(raw)
        self.assertFalse(handoff['sent'])
        self.assertEqual(handoff['chat_url'],'https://wa.me/12025550123')
        code,headers,raw=self.wa_post('attachment',{'draft_id':draft['draft_id'],'grant':handoff['grant'],'index':0})
        self.assertEqual(code,200,raw)
        self.assertEqual(raw,(self.photos/'sample.jpg').read_bytes())
        self.assertEqual(headers['Content-Type'],'application/octet-stream')
        self.assertIn('attachment;',headers['Content-Disposition'])
        self.assertIn('no-store',headers['Cache-Control'])
        code,_,raw=self.call('/api/personal-connector/whatsapp/operations/'+rid)
        self.assertEqual(code,200,raw)
        self.assertNotIn(b'Bonjour',raw)
        self.assertNotIn(b'+12025550123',raw)
        code,_,raw=self.wa_post('send',{'draft_id':draft['draft_id'],'confirmed':True})
        self.assertEqual(code,400)
        self.assertEqual(json.loads(raw)['error'],'CONFIRMATION_REQUIRED')

    def test_whatsapp_mutations_require_local_origin_and_explicit_confirmation(self):
        from uuid import uuid4
        self.enable_connector()
        payload={'request_id':str(uuid4()),'confirmed':True,'alias':'Jana','display_name':'Test','phone':'+12025550123'}
        for origin in [None,'https://evil.example']:
            code,_,raw=self.call('/api/personal-connector/whatsapp/contact',payload,origin)
            self.assertEqual(code,403,raw)
        code,_,raw=self.wa_post('contact',{**payload,'confirmed':False})
        self.assertEqual(code,400,raw)
        code,_,raw=self.call('/api/personal-connector/whatsapp/state')
        self.assertEqual(json.loads(raw)['contacts'],[])

    def test_whatsapp_contact_can_be_deactivated_without_modifying_whatsapp(self):
        from uuid import uuid4
        self.enable_connector();contact=self.pair_wa_contact()
        code,_,raw=self.wa_post('contact-disable',{'request_id':str(uuid4()),'confirmed':True,'contact_id':contact['contact_id']})
        self.assertEqual(code,200,raw)
        self.assertFalse(json.loads(raw)['active'])
        code,_,raw=self.call('/api/personal-connector/whatsapp/state')
        self.assertEqual(json.loads(raw)['contacts'],[])

    def test_whatsapp_prefix_rejects_queries_and_unknown_actions(self):
        code,_,raw=self.call('/api/personal-connector/whatsapp/state?grant=hidden')
        self.assertEqual(code,400,raw)
        code,_,raw=self.wa_post('prepare',{'path':'/etc/passwd'})
        self.assertEqual(code,400,raw)


    def test_proxy_headers_cannot_turn_remote_access_into_local_authority(self):
        for header in ['Forwarded','X-Forwarded-For','X-Real-IP','X-Forwarded-Host','X-Forwarded-Proto','Tailscale-User-Login']:
            with self.subTest(header=header):
                code,_,raw=self.call('/api/personal-connector/whatsapp/state',extra_headers={header:'proxy'})
                self.assertEqual(code,403,raw)
                code,_,raw=self.call('/api/personal-connector/control',{'action':'configure','root':str(self.photos),'confirmed':True},extra_headers={header:'proxy'})
                self.assertEqual(code,403,raw)
        self.assertFalse(self.connector.private_root.exists())

    def test_send_endpoint_requires_loopback_and_does_not_bypass_missing_native_acceptance(self):
        from uuid import uuid4
        self.enable_connector()
        Image.new('RGB',(16,16),'blue').save(self.photos/'sample.jpg')
        _,_,raw=self.wa_post('contact',{'request_id':str(uuid4()),'confirmed':True,'alias':'Jana','display_name':'Synthetic','phone':'+12025550123'})
        contact=json.loads(raw)
        files=self.connector.list_latest_photos()['files']
        _,_,raw=self.wa_post('prepare',{'request_id':str(uuid4()),'contact_id':contact['contact_id'],'text':'Synthetic','file_ids':[files[0]['file_id']]})
        draft=json.loads(raw)
        payload={'request_id':str(uuid4()),'confirmed':True,'draft_id':draft['draft_id'],'digest':draft['digest']}
        for origin in (None,'https://evil.invalid'):
            code,_,_=self.call('/api/personal-connector/whatsapp/send',payload,origin=origin)
            self.assertEqual(code,403)
        code,_,_=self.call('/api/personal-connector/whatsapp/send',payload,extra_headers={'X-Forwarded-For':'127.0.0.1'})
        self.assertEqual(code,403)
        code,_,raw=self.wa_post('send',payload)
        self.assertEqual(code,400);self.assertEqual(json.loads(raw)['error'],'GUI_UNAVAILABLE')
        from app.personal_connector_send import PersonalWhatsAppSender
        self.assertFalse(PersonalWhatsAppSender(__import__('app.personal_connector_whatsapp',fromlist=['PersonalWhatsApp']).PersonalWhatsApp(self.connector)).status(payload['request_id'])['recorded'])

    def test_actual_frontend_preserves_unknown_send_and_never_automatically_reposts(self):
        import subprocess
        result=subprocess.run(['node','--test','tests/personal_connector_frontend.test.cjs'],cwd=Path(__file__).resolve().parents[1],capture_output=True,text=True,timeout=30)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)

    def test_photo_preview_requires_local_origin_and_pinned_current_draft(self):
        from uuid import uuid4
        import base64
        import io
        self.enable_connector()
        Image.new('RGB',(16,16),'blue').save(self.photos/'sample.jpg')
        contact=self.pair_wa_contact()
        file=self.connector.list_latest_photos()['files'][0]
        _,_,raw=self.wa_post('prepare',{'request_id':str(uuid4()),'contact_id':contact['contact_id'],'text':'Synthetic','file_ids':[file['file_id']]})
        draft=json.loads(raw);payload={'draft_id':draft['draft_id'],'digest':draft['digest'],'index':0}
        for origin in (None,'https://evil.invalid'):
            code,_,_=self.call('/api/personal-connector/whatsapp/preview-photo',payload,origin=origin)
            self.assertEqual(code,403)
        code,headers,raw=self.wa_post('preview-photo',payload)
        self.assertEqual(code,200,raw);self.assertIn('no-store',headers['Cache-Control'])
        preview=json.loads(raw);image=Image.open(io.BytesIO(base64.b64decode(preview['data'])))
        self.assertEqual(image.format,'JPEG');self.assertEqual(image.size,(16,16))
        code,_,raw=self.wa_post('preview-photo',{**payload,'digest':'0'*64})
        self.assertEqual(code,400);self.assertEqual(json.loads(raw)['error'],'CONFLICT')
        Image.new('RGB',(16,16),'red').save(self.photos/'sample.jpg')
        code,_,raw=self.wa_post('preview-photo',payload)
        self.assertEqual(code,400);self.assertEqual(json.loads(raw)['error'],'FILE_CHANGED')
