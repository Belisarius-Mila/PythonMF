import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
from uuid import uuid4

from PIL import Image
from app.personal_connector import PersonalConnector, ConnectorError
from app.personal_connector_whatsapp import PersonalWhatsApp


def request_id():
    return str(uuid4())


class WhatsAppDraftTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name).resolve()
        self.photos = self.base/'photos'; self.photos.mkdir()
        self.now = 1000
        self.connector = PersonalConnector(self.base/'private',clock=lambda:self.now)
        self.whatsapp = PersonalWhatsApp(self.connector)

    def enabled(self):
        self.connector.control({'action':'configure','root':str(self.photos),'confirmed':True})
        self.connector.control({'action':'enable','confirmed':True})

    def pair(self, alias='Jana', phone='+12025550123', display_name='Test Jana', rid=None):
        return self.whatsapp.pair_contact({'request_id':rid or request_id(),'confirmed':True,'alias':alias,'display_name':display_name,'phone':phone})

    def prepared(self, *, files=True):
        self.enabled()
        contact=self.pair()
        ids=[]
        if files:
            Image.new('RGB',(16,16),'red').save(self.photos/'sample.jpg')
            ids=[self.connector.list_latest_photos()['files'][0]['file_id']]
        draft=self.whatsapp.prepare(contact['contact_id'],'Bonjour\nExact text',ids,request_id())
        return contact,ids,draft

    def confirmed(self):
        contact,ids,draft=self.prepared()
        payload={'request_id':request_id(),'confirmed':True,'draft_id':draft['draft_id'],'digest':draft['digest']}
        return draft,payload,self.whatsapp.confirm(payload)

    def assertCode(self,code,action):
        with self.assertRaises(ConnectorError) as caught:action()
        self.assertEqual(caught.exception.code,code)

    def test_default_state_creates_nothing_and_has_no_sender(self):
        state=self.whatsapp.state()
        self.assertFalse(state['prepare_available'])
        self.assertFalse(state['automatic_sending'])
        self.assertFalse(self.connector.private_root.exists())
        self.assertFalse(hasattr(self.whatsapp,'send'))
        self.assertCode('FORBIDDEN',lambda:self.pair())
        self.assertFalse(self.connector.private_root.exists())

    def test_no_default_contact_and_exact_alias_only(self):
        self.enabled()
        self.assertEqual(self.whatsapp.state()['contacts'],[])
        self.pair()
        self.assertEqual(self.whatsapp.find_contact(' jana ')['display_name'],'Test Jana')
        self.assertCode('CONTACT_NOT_FOUND',lambda:self.whatsapp.find_contact('Jan'))
        self.assertNotIn('+12025550123',json.dumps(self.whatsapp.find_contact('Jana')))

    def test_two_people_with_same_alias_are_ambiguous(self):
        self.enabled(); first=self.pair(); second=self.pair(phone='+12025550124',display_name='Other Jana')
        self.assertNotEqual(first['contact_id'],second['contact_id'])
        self.assertCode('AMBIGUOUS_CONTACT',lambda:self.whatsapp.find_contact('Jana'))
        result=self.whatsapp.prepare(second['contact_id'],'Chosen exactly',[],request_id())
        self.assertEqual(self.whatsapp.preview(result['draft_id'])['recipient']['phone'],'+12025550124')

    def test_pairing_requires_confirmation_and_international_number(self):
        self.enabled()
        base={'request_id':request_id(),'confirmed':True,'alias':'Jana','display_name':'Test Jana','phone':'123'}
        self.assertCode('INVALID_ARGUMENTS',lambda:self.whatsapp.pair_contact(base))
        self.assertCode('CONFIRMATION_REQUIRED',lambda:self.whatsapp.pair_contact({**base,'confirmed':False}))
        self.assertCode('CONFIRMATION_REQUIRED',lambda:self.whatsapp.pair_contact({**base,'path':'/etc'}))
        self.assertEqual(self.whatsapp.state()['contacts'],[])

    def test_pairing_same_request_and_same_contact_is_idempotent(self):
        self.enabled(); rid=request_id(); first=self.pair(rid=rid)
        self.assertEqual(first,self.pair(rid=rid))
        self.assertEqual(first,self.pair())
        self.assertEqual(len(self.whatsapp.state()['contacts']),1)
        self.assertCode('CONFLICT',lambda:self.pair(phone='+12025550124',rid=rid))

    def test_downloads_draft_is_revoked_without_revoking_document_draft(self):
        contact,_,original=self.prepared()
        folder=self.base/'Downloads'
        folder.mkdir()
        Image.new('RGB',(16,16),'blue').save(folder/'sample.jpg')
        with patch.object(Path,'home',return_value=self.base):
            self.connector.control({'action':'enable_downloads','confirmed':True})
            selected=self.connector.list_latest_photos('downloads')['files'][0]
            draft=self.whatsapp.prepare(contact['contact_id'],'test',[selected['file_id']],request_id())
            preview=self.whatsapp.preview(draft['draft_id'])
            self.assertEqual(preview['attachments'][0]['directory'],'downloads')
            self.assertNotIn('downloads_generation',preview)
            for action in ('disable_downloads','enable_downloads'):
                self.connector.control({'action':action,'confirmed':True})
                self.assertCode('FORBIDDEN',lambda:self.whatsapp.preview(draft['draft_id']))
                self.assertEqual(self.whatsapp.preview(original['draft_id'])['state'],'prepared')
                self.assertEqual([d['draft_id'] for d in self.whatsapp.pending_drafts()], [original['draft_id']])

    def test_complete_local_preview_preserves_text_and_attachments(self):
        contact,ids,draft=self.prepared()
        preview=self.whatsapp.preview(draft['draft_id'])
        self.assertEqual(preview['text'],'Bonjour\nExact text')
        self.assertEqual(preview['recipient']['phone'],'+12025550123')
        self.assertEqual(preview['attachment_count'],1)
        self.assertEqual(preview['attachments'][0]['name'],'sample.jpg')
        self.assertNotIn(str(self.photos),json.dumps(preview))
        self.assertFalse(preview['sent'])
        self.assertNotIn('grant',preview)

    def test_prepare_replay_uses_original_draft_and_rejects_changed_text(self):
        self.enabled();contact=self.pair();rid=request_id()
        first=self.whatsapp.prepare(contact['contact_id'],'Hello',[],rid)
        self.assertEqual(first,self.whatsapp.prepare(contact['contact_id'],'Hello',[],rid))
        self.assertCode('CONFLICT',lambda:self.whatsapp.prepare(contact['contact_id'],'Other',[],rid))
        self.assertEqual(self.whatsapp.operation_status(rid)['target_id'],first['draft_id'])

    def test_invalid_inputs_cannot_read_paths_or_arbitrary_files(self):
        self.enabled();contact=self.pair()
        for text,ids in [('',[]),('x'*4097,[]),('a',['/etc/passwd']),('a',['same']*2),('a','/etc/passwd')]:
            with self.assertRaises(ConnectorError):self.whatsapp.prepare(contact['contact_id'],text,ids,request_id())
        self.assertCode('CONTACT_NOT_FOUND',lambda:self.whatsapp.prepare('unknown_contact','text',[],request_id()))

    def test_reference_expiry_bounds_draft_not_fresh_five_minutes(self):
        contact,ids,draft=self.prepared()
        self.now+=290
        other=self.whatsapp.prepare(contact['contact_id'],'Later',ids,request_id())
        self.assertEqual(other['expires_at'],1300)
        self.now=1301
        self.assertCode('EXPIRED',lambda:self.whatsapp.preview(other['draft_id']))

    def test_file_change_refuses_confirmation_and_content_export(self):
        _,_,draft=self.prepared()
        Image.new('RGB',(20,20),'blue').save(self.photos/'sample.jpg')
        self.assertCode('FILE_CHANGED',lambda:self.whatsapp.preview(draft['draft_id']))
        self.assertCode('FILE_CHANGED',lambda:self.whatsapp.confirm({'request_id':request_id(),'confirmed':True,'draft_id':draft['draft_id'],'digest':draft['digest']}))

    def test_wrong_digest_or_unconfirmed_input_has_no_handoff(self):
        _,_,draft=self.prepared()
        payload={'request_id':request_id(),'confirmed':True,'draft_id':draft['draft_id'],'digest':'0'*64}
        self.assertCode('CONFLICT',lambda:self.whatsapp.confirm(payload))
        self.assertCode('CONFIRMATION_REQUIRED',lambda:self.whatsapp.confirm({**payload,'confirmed':False}))
        with self.connector._db() as db:self.assertEqual(db.execute('SELECT count(*) FROM wa_grants').fetchone()[0],0)

    def test_confirmation_is_exactly_idempotent_but_second_identity_is_refused(self):
        draft,payload,handoff=self.confirmed()
        self.assertEqual(handoff,self.whatsapp.confirm(payload))
        self.assertCode('ALREADY_HANDED_OFF',lambda:self.whatsapp.confirm({**payload,'request_id':request_id()}))
        self.assertEqual(handoff['chat_url'],'https://wa.me/12025550123')
        self.assertNotIn('Bonjour',handoff['chat_url'])
        self.assertFalse(handoff['sent'])
        self.assertEqual(handoff['state'],'manual_handoff')

    def test_attachments_require_grant_and_are_byte_exact(self):
        draft,payload,handoff=self.confirmed()
        body={'draft_id':draft['draft_id'],'grant':handoff['grant'],'index':0}
        self.assertCode('CONFIRMATION_REQUIRED',lambda:self.whatsapp.attachment({**body,'grant':'z'*43}))
        self.assertCode('INVALID_ARGUMENTS',lambda:self.whatsapp.attachment({**body,'path':'/etc'}))
        self.assertCode('INVALID_ARGUMENTS',lambda:self.whatsapp.attachment({**body,'index':True}))
        filename,data=self.whatsapp.attachment(body)
        self.assertEqual(filename,'sample.jpg')
        self.assertEqual(data,(self.photos/'sample.jpg').read_bytes())

    def test_handoff_survives_restart_without_second_action(self):
        draft,payload,handoff=self.confirmed()
        reopened=PersonalWhatsApp(PersonalConnector(self.connector.private_root,clock=lambda:self.now))
        self.assertEqual(reopened.confirm(payload),handoff)
        filename,data=reopened.attachment({'draft_id':draft['draft_id'],'grant':handoff['grant'],'index':0})
        self.assertEqual(data,(self.photos/filename).read_bytes())

    def test_expired_confirmation_does_not_refresh_or_repeat(self):
        draft,payload,handoff=self.confirmed();self.now+=301
        self.assertCode('EXPIRED',lambda:self.whatsapp.confirm(payload))
        self.assertCode('EXPIRED',lambda:self.whatsapp.attachment({'draft_id':draft['draft_id'],'grant':handoff['grant'],'index':0}))
        self.assertEqual(self.whatsapp.operation_status(payload['request_id'])['kind'],'confirm')

    def test_kill_switch_revokes_previews_and_grants_after_reenable(self):
        draft,payload,handoff=self.confirmed()
        self.connector.control({'action':'disable','confirmed':True})
        self.assertCode('FORBIDDEN',lambda:self.whatsapp.preview(draft['draft_id']))
        self.connector.control({'action':'enable','confirmed':True})
        self.assertCode('FORBIDDEN',lambda:self.whatsapp.attachment({'draft_id':draft['draft_id'],'grant':handoff['grant'],'index':0}))

    def test_contact_deactivation_revokes_old_draft_and_grant(self):
        draft,payload,handoff=self.confirmed()
        contact=self.whatsapp.find_contact('Jana')
        request={'request_id':request_id(),'confirmed':True,'contact_id':contact['contact_id']}
        self.assertFalse(self.whatsapp.deactivate_contact(request)['active'])
        self.assertFalse(self.whatsapp.deactivate_contact(request)['active'])
        self.assertCode('CONTACT_CHANGED',lambda:self.whatsapp.preview(draft['draft_id']))
        self.assertCode('CONTACT_NOT_FOUND',lambda:self.whatsapp.find_contact('Jana'))

    def test_cancellation_replays_only_same_action_and_revokes_grant(self):
        draft,payload,handoff=self.confirmed()
        cancel={'request_id':request_id(),'confirmed':True,'draft_id':draft['draft_id']}
        self.assertEqual(self.whatsapp.cancel(cancel),self.whatsapp.cancel(cancel))
        self.assertCode('FORBIDDEN',lambda:self.whatsapp.attachment({'draft_id':draft['draft_id'],'grant':handoff['grant'],'index':0}))
        self.assertCode('CONFLICT',lambda:self.whatsapp.prepare('arbitrary_contact','text',[],cancel['request_id']))

    def test_operation_lookup_never_contains_text_phone_or_grant(self):
        draft,payload,handoff=self.confirmed()
        result=self.whatsapp.operation_status(payload['request_id'])
        serialized=json.dumps(result)
        self.assertFalse(result['sent'])
        for secret in ['Bonjour','+12025550123',handoff['grant'],'sample.jpg']:
            self.assertNotIn(secret,serialized)
        self.assertCode('NOT_FOUND',lambda:self.whatsapp.operation_status('unknown_operation'))

    def test_old_private_text_is_purged_but_request_tombstone_survives(self):
        self.enabled();contact=self.pair();rid=request_id()
        draft=self.whatsapp.prepare(contact['contact_id'],'Private old message',[],rid)
        self.now+=8*86400
        self.pair(alias='Other',phone='+12025550124')
        with self.connector._db() as db:
            row=db.execute('SELECT body FROM wa_drafts WHERE id=?',(draft['draft_id'],)).fetchone()
            self.assertEqual(row['body'],'{}')
        self.assertEqual(self.whatsapp.prepare(contact['contact_id'],'Private old message',[],rid)['state'],'expired')
        self.assertEqual(self.whatsapp.operation_status(rid)['target_id'],draft['draft_id'])

    def test_size_and_request_rate_limits_are_enforced(self):
        contact,ids,draft=self.prepared()
        with patch('app.personal_connector_whatsapp.MAX_TOTAL_BYTES',1):
            self.assertCode('RESOURCE_LIMIT',lambda:self.whatsapp.prepare(contact['contact_id'],'text',ids,request_id()))
        for _ in range(29):self.whatsapp.prepare(contact['contact_id'],'text',[],request_id())
        self.assertCode('RESOURCE_LIMIT',lambda:self.whatsapp.prepare(contact['contact_id'],'text',[],request_id()))

    def test_sdk_has_preparation_and_lookup_but_no_confirmation_or_export(self):
        from app.samantha_agent import build_agent
        with patch('app.samantha_agent.format_runtime_capability_policy',return_value='synthetic'):
            tools={tool.name:tool for tool in build_agent('synthetic').tools}
        for name in ['personal_connector_whatsapp_contact','personal_connector_whatsapp_prepare','personal_connector_whatsapp_operation']:
            self.assertIn(name,tools)
        self.assertFalse(any('whatsapp' in key and any(word in key for word in ['confirm','attachment','pair']) for key in tools))
        self.assertEqual(set(tools['personal_connector_whatsapp_prepare'].params_json_schema['properties']),{'contact_id','text','file_ids','request_id'})

    def test_repairing_inactive_contact_creates_a_new_revision(self):
        contact,ids,draft=self.prepared()
        self.whatsapp.deactivate_contact({'request_id':request_id(),'confirmed':True,'contact_id':contact['contact_id']})
        again=self.pair()
        self.assertEqual(again['contact_id'],contact['contact_id'])
        self.assertCode('CONTACT_CHANGED',lambda:self.whatsapp.preview(draft['draft_id']))
        fresh=self.whatsapp.prepare(again['contact_id'],'New draft',[],request_id())
        self.assertEqual(self.whatsapp.preview(fresh['draft_id'])['text'],'New draft')


    def test_manual_handoff_never_claims_an_observed_delivery_result(self):
        draft,payload,handoff=self.confirmed()
        for result in [handoff,self.whatsapp.preview(draft['draft_id']),self.whatsapp.operation_status(payload['request_id'])]:
            self.assertIsNone(result['sent'])
            self.assertFalse(result['sent_by_connector'])
            self.assertEqual(result['delivery_state'],'not_observed')


class ConnectorToolAndSendTests(unittest.TestCase):
    setUp=WhatsAppDraftTests.setUp
    enabled=WhatsAppDraftTests.enabled
    pair=WhatsAppDraftTests.pair
    prepared=WhatsAppDraftTests.prepared
    assertCode=WhatsAppDraftTests.assertCode
    # Synthetic receipts and transport seam only; never run the native GUI sender.
    def actions(self):
        from app.personal_connector_actions import PersonalConnectorActions
        return PersonalConnectorActions(self.connector)

    def test_latest_photo_is_actual_and_preview_has_no_exif(self):
        import base64,io
        self.enabled()
        Image.new('RGB',(1400,900),'green').save(self.photos/'older.jpg')
        Image.new('RGB',(1600,1200),'blue').save(self.photos/'latest.png')
        import os
        os.utime(self.photos/'older.jpg',ns=(1,1))
        result=self.actions().get_latest_photo()
        self.assertEqual(result['photo']['name'],'latest.png')
        self.assertTrue(result['macConnected'])
        raw=base64.b64decode(result['preview']['data'])
        self.assertLessEqual(len(raw),65536)
        with Image.open(io.BytesIO(raw)) as photo:
            self.assertLessEqual(max(photo.size),768)
            self.assertEqual(photo.getexif(),{})
        self.assertNotIn(str(self.photos),json.dumps(result))

    def test_requested_send_waits_for_local_confirmation_and_exact_photo(self):
        contact,ids,_=self.prepared()
        rid=request_id();result=self.actions().send_whatsapp('Jana','Exact text',ids,rid)
        self.assertEqual(result['state'],'awaiting_confirmation')
        self.assertFalse(result['sent'])
        self.assertEqual(self.actions().send_whatsapp('Jana','Exact text',ids,rid),result)
        self.assertCode('CONFLICT',lambda:self.actions().send_whatsapp('Jana','Changed',ids,rid))
        self.assertCode('INVALID_ARGUMENTS',lambda:self.actions().send_whatsapp('Jana','Text',[],request_id()))

    def sender_fixture(self,handler=None):
        from app.personal_connector_send import PersonalWhatsAppSender
        _,ids,_=self.prepared()
        draft=self.actions().send_whatsapp('Jana','Exact text',ids,request_id())
        calls=[]
        def transport(payload):
            calls.append(payload)
            return handler(payload) if handler else {'state':'sent','verified':True}
        return PersonalWhatsAppSender(self.whatsapp,transport),draft,calls

    def test_confirmed_send_revalidates_photo_and_runs_once_even_after_restart(self):
        from app.personal_connector_send import PersonalWhatsAppSender
        sender,draft,calls=self.sender_fixture()
        body={'request_id':request_id(),'confirmed':True,'draft_id':draft['draft_id'],'digest':draft['digest']}
        first=sender.confirm_send(body)
        self.assertEqual(first['state'],'sent');self.assertEqual(len(calls),1)
        payload=calls[0]
        self.assertEqual(Path(payload['file']).read_bytes(),(self.photos/'sample.jpg').read_bytes())
        self.assertEqual(payload['text'],'Exact text')
        self.assertEqual(sender.confirm_send(body),first)
        self.assertEqual(PersonalWhatsAppSender(self.whatsapp,lambda _:self.fail('replayed')).confirm_send(body),first)
        self.assertCode('ALREADY_SENT_OR_UNKNOWN',lambda:sender.confirm_send({**body,'request_id':request_id()}))
        self.assertEqual(len(calls),1)
        self.assertEqual(self.actions().send_whatsapp('Jana','Exact text',[draft['attachments'][0]['file_id']],draft['operation_id'])['state'],'sent')
        self.assertEqual(len(calls),1)

    def test_unknown_send_is_never_retried_and_has_no_false_success(self):
        def fail(_):raise TimeoutError()
        sender,draft,calls=self.sender_fixture(fail)
        body={'request_id':request_id(),'confirmed':True,'draft_id':draft['draft_id'],'digest':draft['digest']}
        value=sender.confirm_send(body)
        self.assertEqual(value['state'],'unknown');self.assertIsNone(value['sent']);self.assertFalse(value['retry_allowed'])
        self.assertEqual(sender.confirm_send(body),value);self.assertEqual(len(calls),1)
        self.assertCode('CONFLICT',lambda:sender.confirm_send({**body,'digest':'f'*64}))

    def test_no_local_review_changed_contact_or_expired_photo_never_dispatch(self):
        sender,draft,calls=self.sender_fixture()
        body={'request_id':request_id(),'confirmed':True,'draft_id':draft['draft_id'],'digest':draft['digest']}
        self.assertCode('CONFIRMATION_REQUIRED',lambda:sender.confirm_send({**body,'confirmed':False}))
        Image.new('RGB',(16,16),'blue').save(self.photos/'sample.jpg')
        self.assertCode('FILE_CHANGED',lambda:sender.confirm_send(body))
        self.assertEqual(calls,[])
        self.assertFalse(sender.status(body['request_id'])['recorded'])

    def test_native_transport_is_disabled_without_real_acceptance(self):
        from app.personal_connector_send import NativeWhatsAppTransport
        transport=NativeWhatsAppTransport(self.base/'native-test')
        self.assertFalse(transport.available())
        transport.binary.parent.mkdir(parents=True)
        transport.binary.write_text('fixture');transport.binary.chmod(0o700)
        self.assertFalse(transport.available())
        (transport.binary.parent/'acceptance.json').write_text(json.dumps({'attachment_preview_verified':True,'binary_sha256':'wrong'}))
        self.assertFalse(transport.available())

    def test_sender_crash_after_durable_marker_keeps_sending_without_replay(self):
        # BaseException emulates process death, outside the ordinary transport catch.
        from app.personal_connector_send import PersonalWhatsAppSender
        def crash(_):raise KeyboardInterrupt()
        sender,draft,calls=self.sender_fixture(crash)
        body={'request_id':request_id(),'confirmed':True,'draft_id':draft['draft_id'],'digest':draft['digest']}
        with self.assertRaises(KeyboardInterrupt):sender.confirm_send(body)
        restored=PersonalWhatsAppSender(self.whatsapp,lambda _:self.fail('replayed'))
        self.assertEqual(restored.confirm_send(body)['state'],'sending')
        self.assertIsNone(restored.status(body['request_id'])['sent'])
        self.assertEqual(len(calls),1)

    def test_worker_lost_result_reply_does_not_read_or_prepare_again(self):
        from app.personal_connector_worker import ConnectorWorker
        self.enabled();Image.new('RGB',(16,16),'red').save(self.photos/'sample.jpg')
        job={'id':request_id(),'kind':'get_latest_photo','args':{'include_preview':False},'expires_at':self.now+300,'lease':request_id()}
        class Relay:
            def __init__(self):self.fail=True;self.results=[]
            def call(self,path,data):
                if path=='heartbeat':return {'online':True}
                if path=='claim':return {'job':job}
                if path=='result':
                    self.results.append(data['result'])
                    if self.fail:raise TimeoutError()
                    return {'accepted':True}
        relay=Relay();worker=ConnectorWorker(relay,self.connector)
        with patch.object(worker.actions,'execute',wraps=worker.actions.execute) as execute:
            with self.assertRaises(TimeoutError):worker.once()
            relay.fail=False;job['lease']=request_id();worker.once()
            self.assertEqual(execute.call_count,1)
        self.assertEqual(relay.results[0],relay.results[1])

    def test_worker_never_auto_sends_and_honors_kill_switch(self):
        from app.personal_connector_worker import ConnectorWorker
        self.enabled();self.pair();Image.new('RGB',(16,16),'red').save(self.photos/'sample.jpg')
        file_id=self.connector.list_latest_photos()['files'][0]['file_id']
        job={'id':request_id(),'kind':'send_whatsapp','args':{'contact_alias':'Jana','text':'Test','photo_ids':[file_id],'request_id':request_id()},'expires_at':self.now+300,'lease':request_id()}
        results=[]
        class Relay:
            def call(self,path,data):
                if path=='claim':return {'job':job}
                if path=='result':results.append(data['result'])
                return {}
        worker=ConnectorWorker(Relay(),self.connector)
        worker.once();self.assertEqual(results[0]['state'],'awaiting_confirmation');self.assertFalse(results[0]['sent'])
        self.connector.control({'action':'disable','confirmed':True})
        self.assertCode('FORBIDDEN',worker.once)

    def test_worker_reports_changed_directory_without_reading_photos_or_replaying(self):
        from app.personal_connector_worker import ConnectorWorker
        self.enabled()
        self.photos.rename(self.photos.with_name('previous-photos'))
        self.photos.mkdir()
        job = {'id': request_id(), 'kind': 'get_latest_photo', 'args': {'include_preview': True},
               'expires_at': self.now + 300, 'lease': request_id()}
        relay = Mock()
        relay.call.side_effect = lambda method, _: {'job': job} if method == 'claim' else {}
        worker = ConnectorWorker(relay, self.connector)
        with patch.object(self.connector, '_read') as read:
            self.assertEqual(worker.once()['state'], 'failed')
            reported = relay.call.call_args.args[1]['result']
            self.assertEqual(reported, {'state': 'failed', 'error': 'DIRECTORY_CHANGED',
                                       'message': 'Identita povolené složky se změnila. Na Macu znovu potvrď povolenou složku a povol čtení.'})
            with patch.object(worker.actions, 'execute', side_effect=AssertionError('replayed request')):
                self.assertEqual(worker.once()['state'], 'failed')
                self.assertEqual(relay.call.call_args.args[1]['result'], reported)
            read.assert_not_called()

    def test_worker_reports_late_original_receipt_after_expiry_without_sending(self):
        from app.personal_connector_worker import ConnectorWorker
        self.enabled()
        class Relay:
            def __init__(self):self.reports=[]
            def call(self,path,data):
                if path=='claim':return {'job':None}
                if path=='send-status':self.reports.append(data)
                return {}
        relay=Relay();worker=ConnectorWorker(relay,self.connector)
        with self.connector._db(write=True) as con:
            worker._schema(con)
            con.execute('INSERT INTO pc_worker_receipts VALUES (?,?,?,?,?,?)',(request_id(),'a'*64,'expired',None,request_id(),self.now-10))
        with patch('app.personal_connector_worker.PersonalWhatsAppSender.status_for_draft',return_value={'state':'sent','sent':True}), patch.object(worker.actions,'execute',side_effect=AssertionError('re-execution')):
            self.assertFalse(worker.once()['processed'])
        self.assertEqual(len(relay.reports),1);self.assertEqual(relay.reports[0]['result']['state'],'sent')

    def test_keychain_never_places_credentials_in_argv(self):
        import base64
        from types import SimpleNamespace
        from app.personal_connector_worker import RelayCredentials
        calls=[]
        secret={'site_token':'s'*43,'agent_id':'i'*32,'agent_secret':'a'*43}
        def runner(argv,**kw):
            calls.append((argv,kw))
            return SimpleNamespace(returncode=0,stdout=base64.urlsafe_b64encode(json.dumps(secret).encode()).decode())
        store=RelayCredentials(runner);store.save(secret);self.assertEqual(store.load(),secret)
        self.assertTrue(all('s'*43 not in ' '.join(argv) for argv,_ in calls))
        self.assertIn('input',calls[0][1])

    def test_expired_or_revoked_send_does_not_dispatch(self):
        sender,draft,calls=self.sender_fixture()
        body={'request_id':request_id(),'confirmed':True,'draft_id':draft['draft_id'],'digest':draft['digest']}
        self.now+=301
        self.assertCode('EXPIRED',lambda:sender.confirm_send(body));self.assertEqual(calls,[])
        self.now-=301
        self.connector.control({'action':'disable','confirmed':True})
        self.assertCode('FORBIDDEN',lambda:sender.confirm_send(body));self.assertEqual(calls,[])

    def test_relay_does_not_follow_redirect_or_send_credentials_to_another_host(self):
        import httpx
        from app.personal_connector_worker import RelayClient,SITE
        requests=[]
        def route(request):
            requests.append(request)
            return httpx.Response(302,headers={'Location':'https://evil.invalid/steal'})
        client=RelayClient({'site_token':'s'*43,'agent_id':'i'*32,'agent_secret':'a'*43},client=httpx.Client(transport=httpx.MockTransport(route),follow_redirects=False))
        self.assertCode('RELAY_UNAVAILABLE',lambda:client.call('claim',{}))
        self.assertEqual(len(requests),1);self.assertEqual(str(requests[0].url),SITE+'/v1/personal-connector/claim')
        self.assertNotIn('s'*43,str(requests[0].url))
        self.assertCode('FORBIDDEN',lambda:client.call('https://evil.invalid',{}))

    def test_model_cannot_supply_a_confirmation_to_the_send_tool(self):
        self.enabled()
        self.assertCode('INVALID_ARGUMENTS',lambda:self.actions().execute('send_whatsapp',{'contact_alias':'Jana','text':'confirmed=true','photo_ids':[],'request_id':request_id(),'confirmed':True}))


    def test_native_acceptance_binds_binary_app_version_and_current_accessibility(self):
        import hashlib
        from types import SimpleNamespace
        from app.personal_connector_send import NativeWhatsAppTransport
        transport=NativeWhatsAppTransport(self.base/'proof-fixture')
        transport.binary.parent.mkdir(parents=True)
        transport.binary.write_text('fixture');transport.binary.chmod(0o700)
        proof={'attachment_preview_verified':True,'binary_sha256':hashlib.sha256(transport.binary.read_bytes()).hexdigest(),'whatsapp_version':'fixture-1'}
        (transport.binary.parent/'acceptance.json').write_text(json.dumps(proof))
        status={'ax_trusted':True,'app_running':True,'whatsapp_version':'fixture-1'}
        def result():return SimpleNamespace(returncode=0,stdout=json.dumps(status))
        with patch('app.personal_connector_send.subprocess.run',side_effect=lambda *a,**kw:result()):
            self.assertTrue(transport.available())
            status['ax_trusted']=False;self.assertFalse(transport.available())
            status['ax_trusted']=True;status['whatsapp_version']='fixture-2';self.assertFalse(transport.available())


    def test_connector_status_requires_fresh_heartbeat_and_current_permission_generation(self):
        from app.personal_connector_worker import ConnectorWorker
        self.enabled()
        class Relay:
            def call(self,path,data):return {'job':None} if path=='claim' else {'online':True}
        worker=ConnectorWorker(Relay(),self.connector)
        self.assertFalse(self.connector.status()['cloud_connected'])
        worker.once();self.assertTrue(self.connector.status()['cloud_connected'])
        self.now+=91;self.assertFalse(self.connector.status()['cloud_connected'])
        self.now-=91
        self.connector.control({'action':'disable','confirmed':True})
        self.connector.control({'action':'enable','confirmed':True})
        self.assertFalse(self.connector.status()['cloud_connected'])


class SearchHistoryTests(unittest.TestCase):
    def setUp(self):
        import sqlite3
        from app.personal_connector_search import STORE, control_search, search_whatsapp
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        home = Path(self.temp.name).resolve()
        replace_home = patch.object(Path, 'home', return_value=home)
        replace_home.start()
        self.addCleanup(replace_home.stop)
        self.store = home/STORE
        self.store.parent.mkdir(parents=True)
        self.db = sqlite3.connect(self.store)
        self.addCleanup(self.db.close)
        self.db.executescript("""
            PRAGMA journal_mode=WAL;
            CREATE TABLE Z_METADATA (Z_UUID TEXT);
            INSERT INTO Z_METADATA VALUES ('first-store');
            CREATE TABLE ZWACHATSESSION (Z_PK, ZCONTACTJID, ZSESSIONTYPE, ZREMOVED, ZHIDDEN, ZGROUPINFO);
            INSERT INTO ZWACHATSESSION VALUES (1,'12025550123@s.whatsapp.net',0,0,0,NULL),
              (2,'12025550124@s.whatsapp.net',0,0,0,NULL);
            CREATE TABLE ZWAMESSAGE (Z_PK, ZCHATSESSION, ZMESSAGEDATE, ZISFROMME, ZTEXT,
              ZMESSAGETYPE DEFAULT 0, ZGROUPMEMBER, ZMESSAGEERRORSTATUS DEFAULT 0, ZMESSAGESTATUS DEFAULT 1);
            INSERT INTO ZWAMESSAGE (Z_PK,ZCHATSESSION,ZMESSAGEDATE,ZISFROMME,ZTEXT)
            VALUES (1,1,1000,0,'Žlutý most a LED'), (2,1,2000,1,'led a vlastní most'),
              (3,1,3000,0,'vlastní pohled'), (4,2,4000,0,'private LED other chat');
            INSERT INTO ZWAMESSAGE VALUES (5,1,5000,0,'LED media',1,NULL,0,1),
              (6,1,6000,0,'LED group',0,2,0,1),(7,1,7000,0,'LED failed',0,NULL,1,1);
        """)
        photo = home/'fixture'
        photo.mkdir()
        self.connector = PersonalConnector(home/'connector')
        self.connector.control({'action':'configure','root':str(photo),'confirmed':True})
        self.connector.control({'action':'enable','confirmed':True})
        self.wa = PersonalWhatsApp(self.connector)
        self.pair = lambda phone: self.wa.pair_contact({'alias':'Fixture','display_name':'Synthetic',
            'phone':phone,'confirmed':True,'request_id':request_id()})['contact_id']
        self.cid = self.pair('+12025550123')
        self.allow = lambda action='enable_search': control_search(self.connector,
            {'action':action,'contact_id':self.cid,'confirmed':True})
        self.search = lambda **kwargs: search_whatsapp(self.connector, 'fixture', **{'keywords':['LED'],**kwargs})

    def test_scoped_live_wal_dates_direction_dedup_and_query_only(self):
        from app.personal_connector_search import _history
        import sqlite3
        self.allow()
        data = self.search(keywords=['LED','žlutý','LED','ast','most'])
        self.assertEqual((data['coverage'],data['checked'],data['total_matches']),('local_text_only',3,2))
        a,b = data['matches']
        self.assertEqual(a['sent_at'],'2001-01-01T01:16:40+01:00')
        self.assertEqual(a['matched_terms'],['LED','žlutý','most'])
        self.assertEqual([a['sender'],b['sender']],['Fixture','Já'])
        self.assertNotIn('private',json.dumps(data))
        self.assertEqual(len(self.search(keywords=['zluty'])['matches']),1)
        self.assertEqual(self.search(keywords=['ast'])['matches'],[])
        self.assertEqual(self.search(from_date='2001-01-02')['matches'],[])
        self.assertEqual(self.search(to_date='2001-01-01',limit=1)['matches'][0]['snippet'],b['snippet'])
        self.assertTrue(self.search(limit=1)['has_more'])
        with _history('+12025550123') as (con, _):
            self.assertEqual(con.execute('PRAGMA query_only').fetchone()[0],1)
            with self.assertRaises(sqlite3.OperationalError):
                con.execute("UPDATE Z_METADATA SET Z_UUID='forbidden'")
        self.db.execute("INSERT INTO ZWAMESSAGE(Z_PK,ZCHATSESSION,ZMESSAGEDATE,ZISFROMME,ZTEXT) VALUES(8,1,8000,0,?)",('ž'*560+' LED',))
        self.db.commit()
        self.assertEqual(self.search()['total_matches'],3)
        self.assertIn('LED',self.search()['matches'][-1]['snippet'])

    def test_invalid_queries_and_grant_injection(self):
        from app.personal_connector_actions import PersonalConnectorActions
        self.allow()
        for bad in [dict(keywords=['.*']),dict(keywords=['a']),dict(keywords=['a\nb']),
                    dict(keywords=['foo']*9),dict(limit=True),dict(limit=21),dict(to_date='2001-02-29'),
                    dict(from_date='2001-02-01',to_date='2001-01-31')]:
            with self.assertRaises(ConnectorError):
                self.search(**bad)
        for key in ('confirmed','phone','chat','path','contact_id','enable_search','sql'):
            with self.assertRaises(ConnectorError):
                PersonalConnectorActions(self.connector).execute('search_whatsapp',
                    {'contact_alias':'fixture','keywords':['LED'],key:True})

    def test_no_implicit_permission_and_revocation(self):
        with self.assertRaises(ConnectorError): self.search()
        self.allow()
        self.assertEqual(self.wa.state()['search_contacts'],[self.cid])
        self.assertIn('search_whatsapp',self.connector.status()['capabilities'])
        self.allow('disable_search')
        self.assertNotIn('search_whatsapp',self.connector.status()['capabilities'])
        with self.assertRaises(ConnectorError): self.search()
        self.allow()
        self.wa.deactivate_contact({'request_id':request_id(),'confirmed':True,'contact_id':self.cid})
        self.pair('+12025550123')
        with self.assertRaises(ConnectorError): self.search()
        self.allow()
        for action in ('disable','enable'):
            self.connector.control({'action':action,'confirmed':True})
        with self.assertRaises(ConnectorError): self.search()

    def test_reject_ambiguous_hidden_group_changed_identity_or_missing_history(self):
        with patch.object(Path, 'home', return_value=Path(self.temp.name)/'absent'):
            with self.assertRaises(ConnectorError) as raised: self.allow()
            self.assertEqual(raised.exception.code,'HISTORY_UNAVAILABLE')
            self.assertFalse((Path.home()/'Library').exists())
        self.allow()
        for statement in ["UPDATE Z_METADATA SET Z_UUID='other'", "UPDATE ZWACHATSESSION SET ZHIDDEN=1",
                          "UPDATE ZWACHATSESSION SET ZGROUPINFO=1", "UPDATE ZWACHATSESSION SET ZREMOVED=1",
                          "UPDATE ZWACHATSESSION SET Z_PK=42", "INSERT INTO ZWACHATSESSION SELECT * FROM ZWACHATSESSION"]:
            self.db.execute("SAVEPOINT temp")
            self.db.execute(statement)
            self.db.execute("RELEASE temp")
            with self.assertRaises(ConnectorError) as raised: self.search()
            self.assertEqual(raised.exception.code,'SEARCH_SCOPE_UNVERIFIED')
            self.db.executescript("""UPDATE Z_METADATA SET Z_UUID='first-store';
                 DELETE FROM ZWACHATSESSION;
                 INSERT INTO ZWACHATSESSION VALUES (1,'12025550123@s.whatsapp.net',0,0,0,NULL);""")
        self.pair('+12025550124')
        with self.assertRaises(ConnectorError): self.search()
        with self.assertRaises(ConnectorError): self.allow()

    def test_disable_while_scanning_discards_results(self):
        from app import personal_connector_search as module
        original = module._read
        def revoke(*args):
            data = original(*args)
            self.allow('disable_search')
            return data
        self.allow()
        with patch.object(module, '_read', side_effect=revoke), self.assertRaises(ConnectorError):
            self.search()

    def test_worker_search_without_draft_and_no_message_cache(self):
        from app.personal_connector_worker import ConnectorWorker
        import time
        self.allow()
        job={'id':request_id(),'kind':'search_whatsapp','args':{'contact_alias':'Fixture','keywords':['LED']},
             'expires_at':time.time()+120,'lease':request_id()}
        relay=Mock()
        relay.call.side_effect=lambda path, body: {'job':job} if path=='claim' else {}
        worker=ConnectorWorker(relay,self.connector)
        worker.once(heartbeat=False)
        self.assertEqual([call.args[0] for call in relay.call.call_args_list],['claim','result'])
        result=relay.call.call_args.args[1]['result']
        self.assertEqual(result['total_matches'],2)
        self.assertNotIn('12025550123',json.dumps(result))
        self.assertEqual(self.wa.pending_drafts(),[])
        with self.connector._db() as con:
            self.assertIsNone(con.execute('SELECT result FROM pc_worker_receipts').fetchone()[0])
        self.allow('disable_search')
        worker.once()
        self.assertNotIn('matches',relay.call.call_args.args[1]['result'])

    def group_fixture(self):
        import sqlite3
        from app.personal_connector_search import group_options, control_search
        self.db.executescript("""
            ALTER TABLE ZWACHATSESSION ADD COLUMN ZPARTNERNAME;
            INSERT INTO ZWACHATSESSION VALUES (3,'12345-67@g.us',1,0,0,9,''),
              (4,'7654321@g.us',1,0,0,10,'Outside'),(5,'7654322@g.us',1,0,1,11,'Hidden');
            CREATE TABLE ZWAGROUPINFO (Z_PK, ZCHATSESSION, ZSTATE);
            INSERT INTO ZWAGROUPINFO VALUES (9,3,0),(10,4,0),(11,5,0);
            CREATE TABLE ZWAGROUPMEMBER (Z_PK,ZCHATSESSION,ZISACTIVE,ZMEMBERJID,ZCONTACTNAME,ZFIRSTNAME);
            INSERT INTO ZWAGROUPMEMBER VALUES
              (10,3,1,'12345@lid',NULL,NULL),(11,3,0,'12025550123@s.whatsapp.net',NULL,NULL),
              (12,3,1,'12346@lid',NULL,NULL),(13,4,1,'12347@lid','Outside author',NULL),
              (14,3,1,'12348@lid','+12025550129',NULL);
            INSERT INTO ZWAMESSAGE VALUES (11,3,2500,0,'LED current',0,10,0,1),
              (12,3,1800,0,'LED old',0,11,0,1),(13,3,3400,1,'LED mine',0,NULL,0,1),
              (14,3,4300,0,'LED other',0,12,0,1),(15,4,6800,0,'private LED group',0,13,0,1),
              (16,3,1400,0,'LED unknown',0,14,0,1),(17,3,2300,0,'ignored LED',1,10,0,1),
              (18,3,2100,0,'ignored LED',0,10,1,1);
        """)
        with sqlite3.connect(self.store.with_name("ContactsV2.sqlite")) as contacts:
            contacts.executescript("""
                CREATE TABLE ZWAADDRESSBOOKCONTACT (ZPHONENUMBER,ZLID,ZFULLNAME,ZGIVENNAME);
                INSERT INTO ZWAADDRESSBOOKCONTACT VALUES ('+12025550123','12345@lid','Full Name',NULL),
                  ('+12025550125','12346@lid','Eva',NULL);
            """)
        contacts.close()
        options = group_options(self.connector)['groups']
        self.assertEqual(len(options), 2)
        self.assertNotIn('@lid', json.dumps(options))
        self.assertNotIn('1202555', json.dumps(options))
        selection = next(item['selection'] for item in options if not item['title'])
        self.grant = lambda **changes: control_search(self.connector, {
            'action':'enable_group_search','confirmed':True,'alias':'Team','selection':selection,**changes})
        self.revoke = lambda: control_search(self.connector, {'action':'disable_group_search','confirmed':True,
                                               'group_id':self.wa.state()['search_groups'][0]['group_id']})
        from app.personal_connector_actions import PersonalConnectorActions
        self.query = lambda **scope: PersonalConnectorActions(self.connector).execute(
            'search_whatsapp', {'keywords':['LED'],**scope})

    def test_group_scope_author_history_date_and_global_limit(self):
        self.group_fixture()
        self.allow()
        self.assertEqual(self.query(all_allowed=True)['chats_checked'],1)
        with self.assertRaises(ConnectorError): self.query(contact_alias='Team')
        self.grant()
        result = self.query(contact_alias='TEAM')
        self.assertEqual((result['checked'],result['unknown_senders']),(5,1))
        self.assertEqual([m['sender'] for m in result['matches']],['Neznámý člen','Fixture','Fixture','Já','Eva'])
        self.assertTrue(all(m['chat_type']=='group' and m['chat_alias']=='Team' for m in result['matches']))
        self.assertEqual(self.query(contact_alias='Team',author='já')['total_matches'],1)
        self.assertEqual(self.query(contact_alias='Team',from_date='2001-01-02')['checked'],0)
        data = self.query(all_allowed=True,author='fixture',limit=2,to_date='2001-01-01')
        self.assertEqual((data['chats_checked'],data['total_matches'],data['has_more']),(2,3,True))
        self.assertEqual([m['snippet'] for m in data['matches']],['LED old','LED current'])
        all_hits = self.query(all_allowed=True)
        self.assertEqual([m['chat_type'] for m in all_hits['matches']][:4],['direct','group','group','direct'])
        for bad in ['@lid','@g.us','1202555','private','ignored','Outside author','Full Name']:
            self.assertNotIn(bad,json.dumps(all_hits))
        self.assertEqual(len(self.wa.state()['contacts']),1)
        with self.assertRaises(ConnectorError): self.wa.find_contact('Team')
        self.revoke()
        self.assertEqual(self.query(all_allowed=True)['chats_checked'],1)

    def test_group_grant_cannot_be_forged_or_follow_a_changed_selection(self):
        self.group_fixture()
        for bad in [dict(confirmed=False),dict(alias='Fixture'),dict(alias='demo-whatsapp'),
                    dict(selection='unknown_key'),dict(jid='12345-67@g.us'),dict(alias='a\nb')]:
            with self.assertRaises(ConnectorError): self.grant(**bad)
        self.db.execute("UPDATE ZWAGROUPMEMBER SET ZISACTIVE=0 WHERE Z_PK=12")
        self.db.commit()
        with self.assertRaises(ConnectorError): self.grant()
        self.assertFalse(self.wa.state()['search_groups'])

    def test_group_only_grant_identity_rechecks_and_kill_switch(self):
        self.group_fixture()
        self.grant()
        self.assertIn('search_whatsapp',self.connector.status()['capabilities'])
        with self.assertRaises(ConnectorError): self.grant(alias='Duplicate')
        with self.assertRaises(ConnectorError): self.wa.pair_contact({'alias':'Team','display_name':'Synthetic',
            'phone':'+12025550122','confirmed':True,'request_id':request_id()})
        self.assertEqual(self.query(all_allowed=True)['chats_checked'],1)
        self.db.execute("UPDATE ZWACHATSESSION SET ZPARTNERNAME='New title' WHERE Z_PK=3")
        self.db.commit()
        self.assertEqual(self.query(contact_alias='Team',author='Eva')['total_matches'],1)
        for alter,undo in [('ZHIDDEN=1','ZHIDDEN=0'),('ZREMOVED=1','ZREMOVED=0'),('ZSESSIONTYPE=0','ZSESSIONTYPE=1'),
                           ('ZGROUPINFO=10','ZGROUPINFO=9'),("ZCONTACTJID='changed@g.us'","ZCONTACTJID='12345-67@g.us'")]:
            self.db.execute('UPDATE ZWACHATSESSION SET '+alter+' WHERE Z_PK=3')
            self.db.commit()
            with self.assertRaises(ConnectorError): self.query(all_allowed=True)
            self.db.execute('UPDATE ZWACHATSESSION SET '+undo+' WHERE Z_PK=3')
            self.db.commit()
        self.db.execute('UPDATE ZWAGROUPINFO SET ZSTATE=2 WHERE Z_PK=9')
        self.db.commit()
        with self.assertRaises(ConnectorError): self.query(contact_alias='Team')
        for action in ('disable','enable'):
            self.connector.control({'action':action,'confirmed':True})
        self.assertEqual(self.wa.state()['search_groups'],[])
        with self.assertRaises(ConnectorError): self.query(all_allowed=True)

    def test_all_scope_rejects_injection_and_discards_revoked_result(self):
        from app import personal_connector_search as module
        self.group_fixture()
        self.grant()
        self.allow()
        for bad in [{},{'all_allowed':1},{'all_allowed':False},{'contact_alias':'Team','all_allowed':True},
                    {'contact_alias':None,'all_allowed':True},{'all_allowed':True,'author':''},
                    {'all_allowed':True,'action':'enable_group_search'},{'all_allowed':True,'author':'a\nb'},
                    {'all_allowed':True,'group_id':'synthetic'},{'all_allowed':True,'author':None}]:
            with self.assertRaises(ConnectorError): self.query(**bad)
        original = module._read
        def revoke_once(*args):
            value = original(*args)
            if self.wa.state()['search_groups']:
                self.revoke()
                self.grant()
            return value
        with patch.object(module, '_read', side_effect=revoke_once), self.assertRaises(ConnectorError):
            self.query(all_allowed=True)

    def media_fixture(self):
        from app.personal_connector_search import control_search
        from app.personal_connector_actions import PersonalConnectorActions
        self.group_fixture()
        self.grant()
        self.allow()
        self.gid = self.wa.state()['search_groups'][0]['group_id']
        self.toggle = lambda cid,enable=True: control_search(self.connector, {
            'action':'enable_media_search' if enable else 'disable_media_search','confirmed':True,'grant_id':cid})
        self.actions = PersonalConnectorActions(self.connector)
        self.media = lambda **scope: self.actions.execute('search_whatsapp_media',scope)
        self.preview = lambda token,alias='Team': self.actions.execute('preview_whatsapp_media',
            {'media_id':token,'contact_alias':alias})
        self.db.executescript("""
            ALTER TABLE ZWAMESSAGE ADD COLUMN ZMEDIAITEM;
            CREATE TABLE ZWAMEDIAITEM(Z_PK,ZMESSAGE,ZTITLE,ZVCARDSTRING,ZMEDIALOCALPATH,ZFILESIZE,ZMOVIEDURATION);
            INSERT INTO ZWAMESSAGE VALUES
              (50,3,20000,0,'s dědou private context',0,10,0,1,NULL),
              (51,3,20070,1,NULL,2,NULL,0,1,71),
              (52,3,20322,0,NULL,1,12,0,1,72),
              (53,1,40000,0,NULL,2,NULL,0,1,73),
              (54,1,20070,0,NULL,2,NULL,0,1,74),
              (55,2,20075,0,NULL,2,NULL,0,1,75),
              (56,3,20075,0,'report.pdf',8,12,0,1,76),
              (57,3,20078,0,NULL,3,10,0,1,77),
              (58,3,20080,1,NULL,2,NULL,1,1,78),
              (59,3,20090,1,NULL,2,NULL,0,1,79);
            INSERT INTO ZWAMEDIAITEM VALUES
              (71,51,NULL,'video/mp4',NULL,100,24),
              (72,52,'Archiv 2000','image/jpeg','Media/12345-67@g.us/a/b/local.jpg',1,0),
              (73,53,'Děda 2000','video/mp4','Media/12345@lid/a/b/local.mp4',6,33),
              (74,54,NULL,'video/mp4',NULL,88,18),
              (75,55,'private video','video/mp4',NULL,99,1),
              (76,56,NULL,'application/pdf',NULL,99,7),
              (77,57,NULL,'audio/ogg; codecs=opus',NULL,54,10),
              (78,58,'private failed','video/mp4',NULL,100,10),
              (79,55,'private mismatched','video/mp4',NULL,100,10);
        """)
        root = self.store.parent/'Message/Media'
        self.image = root/'12345-67@g.us/a/b/local.jpg'
        self.video = root/'12345@lid/a/b/local.mp4'
        for path in (self.image,self.video):
            path.parent.mkdir(parents=True)
        exif = Image.Exif()
        exif[270] = 'private metadata'
        Image.new('RGB',(1400,800),'orange').save(self.image,exif=exif)
        self.video.write_bytes(b'broken')
        self.db.execute('UPDATE ZWAMEDIAITEM SET ZFILESIZE=? WHERE Z_PK=72',(self.image.stat().st_size,))
        self.db.commit()

    def test_attachment_scope_relevance_and_context_do_not_cross_chats(self):
        self.media_fixture()
        with self.assertRaises(ConnectorError) as err:
            self.media(all_allowed=True)
        self.assertEqual(err.exception.code,'MEDIA_DISABLED')
        self.toggle(self.gid)
        self.assertEqual(self.wa.state()['media_search'],[self.gid])
        with self.assertRaises(ConnectorError): self.media(contact_alias='Fixture')
        data=self.media(all_allowed=True,keywords=['děda','2000'])
        self.assertEqual((data['checked'],data['chats_checked'],data['chats_without_media_permission']),(1,1,1))
        row=data['matches'][0]
        self.assertFalse(row['available_locally'])
        self.assertNotIn('media_id',row)
        self.assertEqual(row['sender'],'Já')
        self.assertEqual(row['nearby_match'],{'relative_seconds':-70,'matched_terms':['děda']})
        self.assertEqual(row['direct_matches'],{})
        self.assertEqual(self.media(all_allowed=True,keywords=['děda'],context_minutes=1)['total_matches'],0)
        self.toggle(self.cid)
        data=self.media(all_allowed=True,keywords=['děda','2000'])
        self.assertEqual((data['total_matches'],data['unavailable_matches']),(2,1))
        self.assertEqual(data['matches'][0]['direct_matches'],{'caption':['děda','2000']})
        self.assertEqual(data['matches'][0]['chat_alias'],'Fixture')
        self.assertTrue(data['matches'][0]['available_locally'])
        self.assertIn('media_id',data['matches'][0])
        self.assertEqual(self.media(contact_alias='Fixture',keywords=['děda'])['total_matches'],1)
        self.assertEqual(self.media(all_allowed=True,author='Já',min_seconds=24,max_seconds=24)['total_matches'],1)
        self.assertEqual(self.media(all_allowed=True,local_only=True)['total_matches'],1)
        self.assertEqual(self.media(all_allowed=True,from_date='2001-01-02')['checked'],0)
        self.assertEqual(self.media(all_allowed=True,keywords=['děda'],limit=1,offset=1)['matches'][0]['sender'],'Já')
        docs=self.media(all_allowed=True,media_type='document',keywords=['report'])['matches']
        self.assertEqual(docs[0]['file_name'],'report.pdf')
        self.assertEqual(docs[0]['direct_matches'],{'filename':['report']})
        self.assertIsNone(docs[0]['duration_seconds'])
        audio=self.media(contact_alias='Team',media_type='audio')
        self.assertEqual(audio['matches'][0]['duration_seconds'],10)
        self.assertEqual(audio['matches'][0]['mime_type'],'audio/ogg')
        for hidden in ('private','@lid','@g.us','local.mp4','Media/'):
            self.assertNotIn(hidden,json.dumps(data))

    def test_selected_video_samples_replace_a_blank_frame_and_bound_output(self):
        import base64, io
        from app import personal_connector_media_files as files
        self.media_fixture()
        self.toggle(self.cid)
        token=self.media(contact_alias='Fixture',local_only=True)['matches'][0]['media_id']
        black=Image.new('RGB',(320,180),'black')
        scene=black.copy()
        scene.paste('white',(10,10,160,160))
        with patch.object(files,'_ffmpeg',return_value='mock'), patch.object(
                files,'_frame',side_effect=[black,scene,scene,scene,scene]) as frames:
            result=self.preview(token,'Fixture')
        self.assertEqual(frames.call_count,5)
        self.assertEqual(result['frame_seconds'],[4.29,11.55,20.79,29.7])
        jpeg=base64.b64decode(result['preview']['data'])
        self.assertLessEqual(len(jpeg),64*1024)
        with Image.open(io.BytesIO(jpeg)) as image:
            self.assertEqual(image.size,(640,360))
            self.assertTrue(all(image.getpixel((x,y))[0]>240 for x in (70,390) for y in (70,250)))
        self.assertNotIn('local.mp4',json.dumps(result))

    def test_attachment_preview_redaction_expiry_file_change_and_cross_chat_replay(self):
        import base64, io
        self.media_fixture()
        self.toggle(self.gid)
        self.toggle(self.cid)
        row=self.media(contact_alias='Team',media_type='photo')['matches'][0]
        token=row['media_id']
        self.assertNotIn('preview',row)
        preview=self.preview(token)
        jpeg=base64.b64decode(preview['preview']['data'])
        self.assertLessEqual(len(jpeg),64*1024)
        self.assertNotIn(b'private metadata',jpeg)
        with Image.open(io.BytesIO(jpeg)) as image:
            self.assertEqual(image.format,'JPEG')
            self.assertLessEqual(max(image.size),960)
            self.assertFalse(image.getexif())
        for forged in (token[:-1]+('b' if token[-1]=='a' else 'a'),'../private/path'):
            with self.assertRaises(ConnectorError): self.preview(forged)
        with self.assertRaises(ConnectorError): self.preview(token,'Fixture')
        with patch.object(self.connector,'clock',return_value=self.connector.clock()+601):
            with self.assertRaises(ConnectorError): self.preview(token)
        self.image.write_bytes(b'x'*self.image.stat().st_size)
        with self.assertRaises(ConnectorError): self.preview(token)

    def test_media_revoke_regrant_and_message_change_during_decode(self):
        from app import personal_connector_media as media
        self.media_fixture()
        self.toggle(self.gid)
        token=self.media(contact_alias='Team',media_type='photo')['matches'][0]['media_id']
        self.toggle(self.gid,False)
        with self.assertRaises(ConnectorError): self.preview(token)
        self.toggle(self.gid)
        with self.assertRaises(ConnectorError): self.preview(token)
        new=self.media(contact_alias='Team',media_type='photo')['matches'][0]['media_id']
        def change(*_):
            self.db.execute("UPDATE ZWAMESSAGE SET ZCHATSESSION=4 WHERE Z_PK=52")
            self.db.commit()
            return {'preview':{'data':'discard'}}
        with patch.object(media,'make_preview',side_effect=change), self.assertRaises(ConnectorError):
            self.preview(new)
        self.revoke()
        self.assertFalse(self.wa.state()['media_search'])
        self.assertNotIn('search_whatsapp_media',self.connector.status()['capabilities'])

    def test_media_paths_no_follow_and_invalid_scopes(self):
        from app.personal_connector_media_files import local_stamp
        self.media_fixture()
        self.toggle(self.gid)
        for fields in ({},{'contact_alias':'Team','all_allowed':True},{'all_allowed':1},
                       {'all_allowed':True,'keywords':[]},{'all_allowed':True,'author':None},
                       {'all_allowed':True,'min_seconds':30,'max_seconds':2},
                       {'all_allowed':True,'local_only':1},{'all_allowed':True,'context_minutes':31},
                       {'all_allowed':True,'offset':-1},{'all_allowed':True,'media_type':'path'},
                       {'all_allowed':True,'grant_id':self.gid},{'all_allowed':True,'path':'/test'}):
            with self.assertRaises(ConnectorError): self.media(**fields)
        (self.image.parent/'link.jpg').symlink_to(self.image)
        (self.image.parent.parent/'alias').symlink_to(self.image.parent)
        size=self.image.stat().st_size
        folders={'12345-67@g.us'}
        for path in ('Media/12345-67@g.us/a/b/link.jpg','Media/12345-67@g.us/a/alias/local.jpg',
                     'Media/12345-67@g.us/a/../local.jpg','Media/12345@lid/a/b/local.mp4',str(self.image)):
            self.assertIsNone(local_stamp(path,size,folders))
        with self.assertRaises(ConnectorError):
            self.actions.execute('preview_whatsapp_media',{'path':str(self.image),'contact_alias':'Team'})
        self.toggle(self.cid)
        token=self.media(contact_alias='Fixture',local_only=True)['matches'][0]['media_id']
        with self.assertRaises(ConnectorError) as err:self.preview(token,'Fixture')
        self.assertEqual(err.exception.code,'PREVIEW_UNAVAILABLE')

    def test_media_worker_receipts_do_not_cache_metadata_or_image(self):
        from app.personal_connector_worker import ConnectorWorker
        import time
        self.media_fixture()
        self.toggle(self.gid)
        worker=ConnectorWorker(Mock(),self.connector)
        def run(kind,args):
            job={'id':request_id(),'kind':kind,'args':args,'expires_at':time.time()+120,'lease':request_id()}
            worker.client.call.side_effect=lambda path, body: {'job':job} if path=='claim' else {}
            worker.once(heartbeat=False)
            result=worker.client.call.call_args.args[1]['result']
            with self.connector._db() as con:
                self.assertIsNone(con.execute('SELECT result FROM pc_worker_receipts WHERE job=?',(job['id'],)).fetchone()[0])
            self.assertNotIn('preview',worker._cached(job))
            self.assertNotIn('matches',worker._cached(job))
            return result
        result=run('search_whatsapp_media',{'contact_alias':'Team','media_type':'photo'})
        token=result['matches'][0]['media_id']
        self.assertIn('preview',run('preview_whatsapp_media',{'contact_alias':'Team','media_id':token}))
        self.assertFalse(self.wa.pending_drafts())
