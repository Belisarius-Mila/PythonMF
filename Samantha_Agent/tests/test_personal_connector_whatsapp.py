import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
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
        self.assertFalse(any('whatsapp' in key and any(word in key for word in ['confirm','attachment','send','pair']) for key in tools))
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
