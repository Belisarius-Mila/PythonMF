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

    def _rule(self, action, **data):
        from app.personal_connector_policy import control
        return control(self.whatsapp,dict(action=action,confirmed=True,request_id=request_id(),**data))

    def _auto(self, kinds):
        self.enabled()
        contact=self.pair()
        self._rule('wa_master',enabled=True)
        self._rule('wa_permission',recipient_id=contact['contact_id'],mode='auto',allow=kinds)
        return contact

    def test_text_permissions_do_not_follow_contact_list_or_search_grants(self):
        from app.personal_connector_send import NativeWhatsAppTransport
        first = self._auto(['text'])
        second = self.pair('Druhý', '+12025550124', 'Test B')
        self.pair('Třetí', '+12025550125', 'Test C')
        actions = self.actions()
        def message(alias):
            return actions.send_whatsapp(alias,text='Příliš žluťoučký kůň. 🙂',
                                         request_id=request_id(),intent='send_now')
        with patch.object(NativeWhatsAppTransport, 'require_ready',return_value=None), \
             patch.object(NativeWhatsAppTransport, '__call__',return_value={'state':'sent','verified':True}) as send:
            self.assertEqual(message('Druhý')['state'],'awaiting_confirmation')
            self._rule('wa_permission',recipient_id=second['contact_id'],mode='auto',allow=['text'])
            self.assertEqual(message('Druhý')['state'],'sent')
            self.assertEqual(message('Jana')['state'],'sent')
            self.assertEqual(message('Třetí')['state'],'awaiting_confirmation')
            self._rule('wa_permission',recipient_id=first['contact_id'],mode='blocked',allow=[])
            self.assertCode('FORBIDDEN',lambda:message('Jana'))
            self.assertEqual(message('Druhý')['state'],'sent')
            self.assertEqual([call.args[0]['phone'] for call in send.call_args_list],
                             ['+12025550124','+12025550123','+12025550124'])
        self.assertEqual(self.whatsapp.state()['search_contacts'],[])
        self.assertCode('INVALID_ARGUMENTS',lambda:actions.execute('wa_check_self',{'confirmed':True}))

    def test_native_identity_and_new_outgoing_evidence_offline(self):
        import shutil, subprocess, sys
        if sys.platform != 'darwin' or not shutil.which('swiftc'):
            self.skipTest('Swift adapter requires macOS')
        source=(Path(__file__).resolve().parents[1]/'app'/'personal_connector_native.swift').read_text()
        # Compile the actual helpers without the entry point. The clipboard
        # tests use only a private named pasteboard, with no keyboard events.
        helpers, marker, _ = source.partition('if CommandLine.arguments.count==2')
        self.assertTrue(marker)
        import sqlite3
        from contextlib import closing
        from app.personal_connector_groups import STORE
        store=self.base/STORE
        store.parent.mkdir(parents=True)
        with closing(sqlite3.connect(store)) as db:
            db.executescript("""
                CREATE TABLE Z_METADATA (Z_UUID);
                INSERT INTO Z_METADATA VALUES ('test');
                CREATE TABLE ZWACHATSESSION (Z_PK, ZCONTACTJID, ZSESSIONTYPE, ZREMOVED, ZHIDDEN, ZGROUPINFO);
                INSERT INTO ZWACHATSESSION VALUES (1,'12025550123@s.whatsapp.net',0,0,0,NULL);
                CREATE TABLE ZWAMESSAGE (Z_PK INTEGER PRIMARY KEY,ZCHATSESSION,ZISFROMME,ZMESSAGETYPE,
                    ZTEXT,ZMESSAGEDATE,ZSENTDATE,ZMESSAGEERRORSTATUS,ZMESSAGESTATUS,ZSTANZAID);
                INSERT INTO ZWAMESSAGE VALUES (1,1,1,0,'old',0,0,0,8,'old');
            """)
        root='FileManager.default.homeDirectoryForCurrentUser'
        self.assertEqual(helpers.count(root),1)
        helpers=helpers.replace(root,'URL(fileURLWithPath:CommandLine.arguments[1])')
        # Render only synthetic input. No ScreenCaptureKit calls or real UI.
        from PIL import ImageDraw
        card=Image.new('RGB',(480,300),'navy')
        draw=ImageDraw.Draw(card)
        draw.ellipse((45,46,242,242),fill='skyblue')
        draw.line((70,146,132,205,192,87),fill='white',width=9)
        card.save(self.base/'original.png')
        retina=card.resize((960,600),Image.Resampling.BICUBIC)
        retina.save(self.base/'retina.png')
        padded=Image.new('RGBA',(960,602),(0,0,0,0))
        padded.paste(retina,(0,1))
        padded.save(self.base/'fractional.png')
        padded.paste((0,0,0,0),(956,1,960,601))
        padded.save(self.base/'badedge.png')
        card.resize((320,200),Image.Resampling.LANCZOS).save(self.base/'fit.png')
        draw.rectangle((79,70,90,81),fill='red')
        card.save(self.base/'switched.png')
        Image.new('RGB',(480,300),'navy').save(self.base/'empty.png')
        Image.new('RGB',(300,480),'navy').save(self.base/'rotated.png')
        sandbox=self.base/'identity.swift'
        sandbox.write_text(helpers+r'''
precondition(clipboardPhoto("+12025550129",["photo"]))
precondition(!clipboardPhoto(nil,["photo"]))
for kinds in [[],["photo","photo"],["document"],["video"],["photo","document"]] {
 precondition(!clipboardPhoto("+12025550129",kinds))
}
func checkFilePaste(_ mode:String)throws {
 let board=NSPasteboard.withUniqueName()
 defer{board.releaseGlobally();mayHaveSent=false}
 let first=NSPasteboardItem(),second=NSPasteboardItem()
 let opaque=NSPasteboard.PasteboardType("com.example.fixture")
 precondition(first.setString("original",forType:.string) && first.setData(Data([0,5,7]),forType:opaque))
 precondition(second.setString("item 2",forType:.string) && board.writeObjects([first,second]))
 let url=URL(fileURLWithPath:CommandLine.arguments[1]).appendingPathComponent("Obrázek číslo 1.png")
 try Data([0,1,2,3]).write(to:url)
 var pastes=0,frames=0
 func replace(){
  board.prepareForNewContents(with:.currentHostOnly)
  precondition(board.setString("new user copy",forType:.string))
 }
 func run()throws->Int{
  try pastePhotoOnce(board,url,ready:{mode != "lost"},revalidate:{
   if mode=="revoked"{throw Stop.changed}
   if mode=="switched"{replace()}
  },post:{
   pastes+=1
   let item=board.pasteboardItems!.first!
   precondition(!item.types.contains(.string) && item.string(forType:.fileURL)==url.absoluteString)
   let raw=try? Data(contentsOf:URL(string:item.string(forType:.fileURL)!)!)
   precondition(raw==Data([0,1,2,3]) && mayHaveSent)
   if mode=="copied"{replace()}
  },preview:{()->Int? in
   frames+=1
   if mode=="ambiguous"{throw Stop.ambiguous}
   return mode=="timeout" || frames<4 ? nil:7
  },tick:{})
 }
 let result=try? run()
 precondition((result==7)==(mode=="success"))
 let before=["lost","switched","revoked"].contains(mode)
 precondition(pastes==(before ? 0:1) && mayHaveSent == !before)
 if !before {
  let again=try? run()
  precondition(again==nil && pastes==1)
 }
 if ["switched","copied"].contains(mode) {
  precondition(board.string(forType:.string)=="new user copy")
 } else {
  let saved=board.pasteboardItems!
  precondition(saved.count==2 && saved[0].string(forType:.string)=="original")
  precondition(saved[0].data(forType:opaque)==Data([0,5,7]) && saved[1].string(forType:.string)=="item 2")
 }
}
for mode in ["success","lost","revoked","switched","copied","timeout","ambiguous"]{try checkFilePaste(mode)}
let ownPreview="Moje poznámky (Vy)",numberPreview="+12025550129",pngPreview="Míca.png"
func acceptsPreview(_ chips:[String],shown:[String]=[pngPreview],expected:[String]=[pngPreview],
                    header:String=ownPreview,phone:String?=numberPreview)->Bool {
 previewBinding(phone,header,chips,expected,shown)
}
precondition(acceptsPreview(["Vy"]))
precondition(acceptsPreview(["Vy"],shown:["b.pdf",pngPreview],expected:[pngPreview,"b.pdf"]))
precondition(acceptsPreview(["+1 202 555 0129"],header:"Fixture"))
for chips in [[],["Vy","Vy"],["Vy","Other"],["Vy 2"],["Other"],[numberPreview]] {
 precondition(!acceptsPreview(chips))
}
for files in [[],["Other.png"],[pngPreview,"b.pdf"],[pngPreview,pngPreview],["Mi\u{301}ca.png"]] {
 precondition(!acceptsPreview(["Vy"],shown:files))
}
precondition(!acceptsPreview(["Vy"],shown:[],expected:[]))
precondition(!acceptsPreview(["Vy"],header:"Fixture"))
precondition(!acceptsPreview(["Fixture"],header:"Fixture"))
precondition(!acceptsPreview(["+12025550120"],header:"Fixture"))
precondition(!acceptsPreview(["Vy"],phone:nil))
precondition(!acceptsPreview(["Vy"],phone:""))
func samplePreview(_ name:String)throws->Data {
 try Data(contentsOf:URL(fileURLWithPath:CommandLine.arguments[1]).appendingPathComponent(name+".png"))
}
func renderPreview(_ name:String)throws->CGImage {
 let source=CGImageSourceCreateWithData(try samplePreview(name) as CFData,nil)!
 return CGImageSourceCreateImageAtIndex(source,0,nil)!
}
func testPreview()throws {
 let original=try samplePreview("original")
 let digest=SHA256.hash(data:original).map{String(format:"%02x",$0)}.joined()
 let reference=try PhotoReference(original,digest)
 precondition((try? PhotoReference(samplePreview("switched"),digest))==nil)
 for name in ["original","retina","fit","rotated","empty","switched"] {
  let matches=try reference.matches(renderPreview(name))
  precondition(matches==["original","retina","fit"].contains(name),name)
 }
 let blank=try samplePreview("empty")
 let flat=try PhotoReference(blank,SHA256.hash(data:blank).map{String(format:"%02x",$0)}.joined())
 let blankMatch=try flat.matches(renderPreview("empty"))
 precondition(!blankMatch)
 let window=CGRect(x:-100,y:50,width:1200,height:850)
 let crop=try reference.crop(window:window,photo:CGRect(x:0,y:140,width:800,height:500))
 precondition(crop==CGRect(x:260,y:190,width:480,height:300))
 if #available(macOS 14.0,*) {
  let box=CGSize(width:1424,height:807)
  let fractional=CGRect(x:472,y:253.5,width:480,height:300)
  let planned=try PhotoCapture(crop:fractional,window:box,scale:2)
  precondition(planned.config.sourceRect==CGRect(x:472,y:253,width:480,height:301))
  precondition(planned.config.width==960 && planned.config.height==602)
  precondition(planned.pixels==CGRect(x:0,y:1,width:960,height:600))
  let aligned=try reference.matches(planned.extract(renderPreview("fractional")))
  let opaqueEdgeMissing=try reference.matches(planned.extract(renderPreview("badedge")))
  precondition(aligned && !opaqueEdgeMissing)
  precondition((try? planned.extract(renderPreview("retina")))==nil)
  let both=try PhotoCapture(crop:fractional.offsetBy(dx:0.5,dy:0),window:box,scale:2)
  precondition(both.pixels==CGRect(x:1,y:1,width:960,height:600))
  let integer=try PhotoCapture(crop:crop,window:box,scale:1)
  precondition(integer.pixels==CGRect(x:0,y:0,width:480,height:300))
  for scale:CGFloat in [0,1.3,5,.infinity,.nan] {
   precondition((try? PhotoCapture(crop:fractional,window:box,scale:scale))==nil)
  }
  precondition((try? PhotoCapture(crop:fractional.offsetBy(dx:-473,dy:0),window:box,scale:2))==nil)
 }
 for bad in [CGRect(x:-110,y:50,width:480,height:300),CGRect(x:10,y:100,width:48,height:30)] {
  precondition((try? reference.crop(window:window,photo:bad))==nil)
 }
 let sample:Int=try captureValue {reply in reply(1)}
 precondition(sample==1)
 let rejected:Int?=try? captureValue {reply in reply(nil)}
 precondition(rejected==nil)
}
try testPreview()
for state in [AppFocus.confirmed,.noValue,.other,.unavailable] {
 for active in [true,false] {for owned in [true,false] {for single in [true,false] {
  let allowed=canRestoreWindow(state,active:active,owned:owned,soleMinimized:single)
  precondition(allowed == (active && owned && single && (state == .confirmed || state == .noValue)))
 }}}
}
func checkPress(_ samples:[AppFocus],open:Int,expected:String?,reject:Bool=false)throws {
 var attempts=0,reads=0,remaining=samples
 do {
  try selectOnce(pressRow:{
   attempts+=1
   if reject{throw Stop.unavailable}
  },focus:{ remaining.isEmpty ? samples.last!:remaining.removeFirst() },
    pickerOpen:{reads+=1;return reads<=open},tick:{})
  precondition(expected==nil)
 }catch{precondition(checkStage==expected)}
 precondition(attempts == (samples.first == .confirmed ? 1:0))
}
try checkPress([.confirmed,.confirmed,.noValue,.confirmed],open:1,expected:nil)
try checkPress([.confirmed],open:100,expected:"selection_no_effect")
try checkPress([.noValue],open:0,expected:"selection_focus")
try checkPress([.confirmed,.other,.confirmed],open:0,expected:"selection_focus")
try checkPress([.confirmed,.unavailable],open:0,expected:"selection_focus")
try checkPress([.confirmed],open:0,expected:"selection_rejected",reject:true)
// Simulate AX snapshots only. No UI, clipboard, keypresses or sending.
let targetPath="/fixture/Nová příloha.png"
func checkPath(_ fields:[Int?],_ values:[String?],expected:String?,writes:Int=1)throws {
 var samples=fields,content=values,edits=0,confirmations=0
 do {
  try enterAttachmentPath(targetPath,focused:{
   samples.isEmpty ? fields.last! : samples.removeFirst()
  },write:{field in
   precondition(field==7)
   edits+=1
  },read:{field in
   precondition(field==7)
   return content.isEmpty ? values.last! : content.removeFirst()
  },confirm:{field in
   precondition(field==7)
   confirmations+=1
  },tick:{})
  precondition(expected==nil)
 } catch {precondition(checkStage==expected)}
 precondition(edits==writes && confirmations==(expected==nil ? 1:0))
}
try checkPath([nil,nil,nil,6,nil,7,7],["/fixture/old.png",nil,targetPath],expected:nil)
try checkPath([nil],[],expected:"attachment_path_dialog",writes:0)
try checkPath([7,7,8],[],expected:"attachment_path_dialog",writes:0)
try checkPath([7,7,7,nil],[targetPath],expected:"attachment_path_value")
try checkPath([7,7,7,7,8],[targetPath],expected:"attachment_path_value")
try checkPath([7],["/fixture/old.png"],expected:"attachment_path_value")
try checkPath([7],[targetPath,targetPath,"/other.png"],expected:"attachment_path_value")
try checkPath([7],[targetPath.decomposedStringWithCanonicalMapping],expected:"attachment_path_value")
try checkPath([7],[targetPath+" "],expected:"attachment_path_value")
try checkPath([7],[nil],expected:"attachment_path_value")
func checkCancel(_ frames:[Int?],_ expected:[String],lost:Bool=false){
 var pending=frames,events=[String]()
 try? cancelAttachmentPanel(owned:7,current:{
  if lost{throw Stop.changed}
  return pending.isEmpty ? frames.last! : pending.removeFirst()
 },close:{_ in events.append("close")},cancel:{events.append("cancel")},tick:{})
 precondition(events==expected)
}
checkCancel([7,7,nil],["close","cancel"])
checkCancel([nil],["cancel"])
checkCancel([7],["close"])
checkCancel([7,8,nil],["close"])
checkCancel([8],[])
checkCancel([nil,8],[])
checkCancel([],[],lost:true)
precondition(editorValue(.noValue,nil,0)=="")
precondition(editorValue(.noValue,nil,nil)==nil)
precondition(editorValue(.noValue,nil,1)==nil)
precondition(editorValue(.cannotComplete,nil,0)==nil)
precondition(editorValue(.success,nil,0)==nil)
precondition(editorValue(.success,"",1)==nil)
precondition(editorValue(.success,"",0)=="")
precondition(editorValue(.success,"Příloha 😀",nil)=="Příloha 😀")
// The previous header can be visible once, disappear, then be replaced.
var frames:[String?]=["old",nil,nil,"new",nil,"new","new","unused"]
let stable=try stableChat({ frames.removeFirst() },tick:{})
precondition(stable=="new" && frames.count==1)
for blocked in [false,true] {
 var reads=0
 do {
  let _:String=try stableChat({
   reads+=1
   if blocked && reads==2 {throw Stop.changed}
   return reads % 2 == 0 ? nil : "transient"
  },tick:{})
  preconditionFailure("An unstable or interrupted transition was accepted")
 }catch Stop.changed {precondition(blocked && reads==2)}
 catch Stop.unavailable {precondition(!blocked && reads==24)}
}
let unnamed:[String:Any]=["title":"","untitled":true,"members":3,"binding":String(repeating:"0",count:64)]
let preview=["display_name":"Local","alias":"Local"]
precondition(groupBinding("",unnamed,preview,"Local"))
precondition(!groupBinding("",unnamed,preview,"Other"))
precondition(!groupBinding("Local",unnamed,preview,"Local"))
precondition(!groupBinding("",["title":""],preview,"Local"))
precondition(groupBinding("Real",["title":"Real"],["display_name":"Real"],"Local"))
precondition(!groupHeader("","",""))
precondition(!groupHeader("","Generated","Different"))
precondition(!groupHeader("","Moje poznámky (Vy)","Moje poznámky (Vy)"))
precondition(groupHeader("","Generated","Generated"))
precondition(!groupHeader("Real","Other","Other"))
let number="+12025550123"
let other="+12025550124"
let row="\u{2068}Test\u{2069} (\u{200e}Vy), Moje poznámky"
precondition((try? uniquePhone(["Test", "+ 1 2 0,2 5 5 5 0 1 2 3", number]))==number)
precondition((try? uniquePhone([number,other]))==nil)
precondition((try? uniquePhone(["Test "+number]))==nil)
precondition((try? uniquePhone(["Test"]))==nil)
precondition(accountNumber("+0123456789")==nil)
precondition(selfResult("Test",[row]))
precondition(!selfResult("Test",[row,row]))
precondition(!selfResult("Other",[row]))
precondition(!selfResult("Test",["Test"]))
let p=Payload(phone:number,group:nil,group_id:nil,text:"Český text\n🙂",file:nil,sha256:nil,
              files:[],automatic:true,expires_at:0,request_id:"",generation:"",digest:"")
let base="Vaše zpráva, "+p.text+", 12:00, odesláno uživateli "
let msg=base+"Test, doručeno"
precondition(proof([msg],[],"Test",p)=="delivered")
let marked=msg.replacingOccurrences(of:"Vaše zpráva, ",with:"\u{200e}Vaše zpráva, \u{200e}")
precondition(proof([marked],[],"Test",p)=="delivered")
precondition(proof([msg.replacingOccurrences(of:"🙂",with:"🙂, extra")],[],"Test",p)==nil)
precondition(proof([msg.replacingOccurrences(of:"🙂",with:"\u{200e}🙂")],[],"Test",p)==nil)
precondition(proof([msg],[],"Other",p)==nil)
precondition(proof([msg,msg],[],"Test",p)==nil)
precondition(proof([msg],[base+"Test, odesláno"],"Test",p)==nil)
precondition(proof(["Citace "+msg],[],"Test",p)==nil)
precondition(proof([msg.replacingOccurrences(of:"🙂",with:"🙂?")],[],"Test",p)==nil)
let title="Moje poznámky (Vy)"
precondition(proof([base+"Vy"],[],title,p,own:true)==nil)
precondition(proof([base+"Vy, odesláno"],[],title,p,own:true)=="unknown")
precondition(proof([base+"Vy, doručeno"],[],"Test",p,own:true)==nil)
precondition(proof([base+"Vy, přečteno příjemcem"],[],title,p,own:true)=="read")
let previewLine="\u{200e}Vaše zpráva, "+p.text+", 12:00, \u{200e}Odesláno uživateli \u{200e}Vy"
let seen=previewLine+", \u{200e}Přečteno příjemcem"
precondition(previewProof(seen,"prior",title,p,own:true)=="read")
let direct="\u{200e}Vaše zpráva, "+p.text+", 18:12, \u{200e}Odesláno uživateli Test, \u{200e}Doručeno"
precondition(previewProof(direct,"prior","Test",p,own:false)=="delivered")
precondition(previewProof(direct,"prior","Other",p,own:false)==nil)
precondition(previewProof(direct,"","Test",p,own:false)==nil)
precondition(previewProof(seen,"",title,p,own:true)==nil)
precondition(previewProof(seen,seen,title,p,own:true)==nil)
precondition(previewProof(seen,previewLine+", odesláno",title,p,own:true)==nil)
precondition(previewProof(seen,"prior","Other",p,own:true)==nil)
precondition(previewProof(previewLine,"prior",title,p,own:true)==nil)
precondition(previewProof("Citace "+seen,"prior",title,p,own:true)==nil)
precondition(previewProof(seen.replacingOccurrences(of:"🙂",with:"🙂?"),"prior",title,p,own:true)==nil)
precondition(previewProof(seen.replacingOccurrences(of:"Vy,",with:"Test,"),"prior","Test",p,own:false)=="read")
let lower=Date.timeIntervalSinceReferenceDate-10
let start=DirectReceipt.read(p)!
precondition(DirectReceipt.read(p,since:start,after:lower)==nil)
let stub=URL(fileURLWithPath:CommandLine.arguments[1]).appendingPathComponent("Library/Group Containers/group.net.whatsapp.WhatsApp.shared/ChatStorage.sqlite")
var db:OpaquePointer?
precondition(sqlite3_open_v2(stub.path,&db,SQLITE_OPEN_READWRITE,nil)==SQLITE_OK)
func sql(_ query:String){precondition(sqlite3_exec(db,query,nil,nil,nil)==SQLITE_OK)}
func fresh()->Bool {DirectReceipt.read(p,since:start,after:lower) != nil}
sql("INSERT INTO ZWAMESSAGE VALUES (2,1,1,0,'\(p.text)',\(lower+1),NULL,0,8,'id')")
precondition(!fresh())
sql("UPDATE ZWAMESSAGE SET ZSENTDATE=\(lower+2) WHERE Z_PK=2")
precondition(fresh())
for (key,bad,good) in [("ZCHATSESSION","2","1"),("ZISFROMME","0","1"),("ZMESSAGEERRORSTATUS","1","0"),("ZMESSAGESTATUS","0","8"),("ZSTANZAID","''","'id'"),("ZTEXT","'wrong'","'\(p.text)'"),("ZMESSAGEDATE","0","\(lower+1)")] {
 sql("UPDATE ZWAMESSAGE SET \(key)=\(bad) WHERE Z_PK=2")
 precondition(!fresh())
 sql("UPDATE ZWAMESSAGE SET \(key)=\(good) WHERE Z_PK=2")
}
precondition(fresh())
sql("INSERT INTO ZWAMESSAGE VALUES (3,1,1,0,'\(p.text)',\(lower+1),\(lower+2),0,8,'id2')")
precondition(!fresh())
sqlite3_close(db)
''')
        binary=self.base/'verify-identity'
        subprocess.run(['swiftc',str(sandbox),'-lsqlite3','-o',str(binary)],check=True,timeout=90)
        subprocess.run([str(binary),str(self.base)],check=True,timeout=10,stdin=subprocess.DEVNULL)

    def test_self_check_never_dispatches_or_creates_acceptance(self):
        from app.personal_connector_send import NativeWhatsAppTransport
        from types import SimpleNamespace
        t=NativeWhatsAppTransport(self.base/'test')
        def check(**overrides):
            result={'self_verified':True,'sends_performed':0,'untrusted':'ignored',**overrides}
            return SimpleNamespace(returncode=0,stdout=json.dumps(result))
        with patch.object(t,'preflight',return_value={'app_running':True,'ax_trusted':True,'session_ready':True}), \
             patch('app.personal_connector_send.subprocess.run',return_value=check()) as run:
            self.assertEqual(t.check_self(),{'self_verified':True,'sends_performed':0})
            self.assertEqual(run.call_args.args[0],[str(t.binary),'--check-self'])
            self.assertNotIn('input',run.call_args.kwargs)
            for stage, message in [('selection_focus','zaměření'),('selection_no_effect','zůstal otevřený'),
                                   ('selection_rejected','nepotvrdil stisk'),('window_restore','obnovit okno')]:
                run.return_value=check(self_verified=False,stage=stage)
                with self.assertRaisesRegex(ConnectorError,message):
                    t.check_self()
            for raw in (check(self_verified=False),check(sends_performed=1),check(sends_performed=False),check(self_verified=False,stage='card'),
                        SimpleNamespace(returncode=0,stdout='invalid')):
                run.return_value=raw
                self.assertCode('SELF_UNVERIFIED',t.check_self)
        with patch.object(t,'preflight',return_value={'session_ready':False}):
            self.assertCode('GUI_UNAVAILABLE',t.check_self)
        self.assertFalse((t.binary.parent/'acceptance.json').exists())

    def test_picker_diagnostic_is_redacted_local_and_never_resends(self):
        from app.personal_connector_send import NativeWhatsAppTransport, PersonalWhatsAppSender
        self.enabled(); self.pair()
        transport=NativeWhatsAppTransport(self.connector.private_root)
        sender=PersonalWhatsAppSender(self.whatsapp,transport)
        for stage in ('selection_no_effect','selection_focus','private-name',['selection_focus'],None):
            draft=self.actions().send_whatsapp('Jana','Fixture',request_id=request_id())
            body=dict(request_id=request_id(),confirmed=True,draft_id=draft['draft_id'],digest=draft['digest'])
            value=dict(state='failed',send_attempted=False,stage=stage,raw='private-name')
            with patch.object(transport,'_checked_target',return_value=(transport.binary,'26.49.74')), \
                 patch('app.personal_connector_send.subprocess.run',return_value=Mock(
                     returncode=0,stdout=json.dumps(value))) as run:
                result=sender.confirm_send(body)
                self.assertEqual(sender.confirm_send(body),result)
                run.assert_called_once()
            self.assertEqual(result['state'],'failed')
            self.assertFalse(result['retry_allowed'])
            self.assertNotIn('stage',result)
            with self.connector._db() as db:
                raw=db.execute('SELECT result FROM wa_sends WHERE id=?',(body['request_id'],)).fetchone()[0]
            self.assertNotIn('private-name',raw)
            self.assertEqual(json.loads(raw).get('stage'),stage if stage in ('selection_focus','selection_no_effect') else None)

    def test_attachment_error_survives_relay_restart_without_replay_or_private_details(self):
        from app.personal_connector_send import PersonalWhatsAppSender, NativeWhatsAppTransport, _ATTACHMENT_HINTS
        from app.personal_connector_worker import ConnectorWorker
        self._auto(['photo','text'])
        Image.new('RGB',(16,16),'blue').save(self.photos/'private-name.png')
        photo=self.actions().list_whatsapp_files('documents','photo',1)['files'][0]['file_id']
        rid=request_id()
        job={'id':request_id(),'kind':'send_whatsapp','args':{'request_id':rid,'contact_alias':'Jana',
             'photo_ids':[photo],'text':'private-caption','intent':'send_now'},
             'lease':request_id(),'expires_at':self.now+300}
        relay=Mock()
        relay.call.side_effect=lambda path,body:{'job':job} if path=='claim' else {}
        def reply(stage):
            return Mock(returncode=0,stdout=json.dumps(dict(state='failed',send_attempted=False,
                        stage=stage,error='private-name',message='private-caption')))
        transport=NativeWhatsAppTransport(self.connector.private_root)
        with patch.object(NativeWhatsAppTransport,'_checked_target',return_value=(transport.photo_binary,'26.49.74')), \
             patch('app.personal_connector_send.subprocess.run',return_value=reply('attachment_path_value')) as run:
            for _ in range(2):
                job['lease']=request_id()
                self.assertEqual(ConnectorWorker(relay,self.connector).once()['state'],'failed')
            run.assert_called_once()
        reports=[c.args[1]['result'] for c in relay.call.call_args_list if c.args[0]=='result']
        self.assertEqual(len(reports),2)
        self.assertEqual(reports[0],reports[1])
        receipt=PersonalWhatsAppSender(self.whatsapp).status(rid)
        self.assertEqual(reports[0],{**receipt,'request_id':rid})
        self.assertEqual(receipt['error'],'ATTACHMENT_PATH_VALUE')
        self.assertFalse(receipt['sent'] or receipt['retry_allowed'])
        self.assertNotIn('private-',json.dumps(receipt))
        self.assertNotIn('stage',receipt)
        for stage in [*_ATTACHMENT_HINTS,'attachment_private-name',None,['attachment_panel']]:
            for state in ('failed','unknown','sent'):
                row=dict(id=rid,draft='d',state=state,result=reply(stage).stdout)
                public=PersonalWhatsAppSender._view(row)
                if state=='failed' and isinstance(stage,str) and stage in _ATTACHMENT_HINTS:
                    self.assertEqual(public['error'],stage.upper())
                    self.assertEqual(public['message'],_ATTACHMENT_HINTS[stage])
                else:
                    self.assertNotIn('error',public)
                    self.assertNotIn('message',public)

    def test_scoped_text_photo_multiple_documents_and_video(self):
        import shutil,subprocess
        self._auto(['text','photo','multiple','document','video'])
        actions=self.actions()
        exact='Příliš žluťoučký kůň.\n\nDruhý řádek.😘💋'
        def send(**fields):
            return actions.send_whatsapp('Jana',request_id=request_id(),intent='send_now',**fields)
        originals=[]
        class Sink:
            def available(self,**kwargs):return True
            def __call__(self,payload):
                originals.append((payload['text'],[Path(f['file']).read_bytes() for f in payload.get('files',[])]))
                return {'state':'sent','verified':True,'delivery_status':'unknown'}
        with patch('app.personal_connector_send.NativeWhatsAppTransport',return_value=Sink()):
            result=send(text=exact)
            self.assertTrue(result['send_verified'])
            self.assertFalse(result['delivery_verified'])
            self.assertEqual(originals[0],(exact,[]))
            Image.new('RGB',(16,16),'blue').save(self.photos/'test.png')
            photo=actions.list_whatsapp_files('documents','photo',1)['files'][0]['file_id']
            self.assertEqual(send(photo_ids=[photo])['state'],'sent')
            self.assertEqual(originals[1][1],[(self.photos/'test.png').read_bytes()])
            downloads=self.base/'Downloads';downloads.mkdir()
            with patch('pathlib.Path.home',return_value=self.base):
                self.connector.control({'action':'enable_downloads','confirmed':True})
                for n in range(3):
                    Image.new('RGB',(n+8,12),'yellow').save(downloads/f'test{n}.png')
                selected=actions.list_whatsapp_files('downloads','photo',3)['files']
                self.assertEqual(len(selected),3)
                self.assertEqual(send(photo_ids=[item['file_id'] for item in selected])['state'],'sent')
                self.assertEqual(originals[2][1],[(downloads/item['name']).read_bytes() for item in selected])
            self._rule('wa_directory',directory='documents',allow=['document','video'])
            Image.new('RGB',(16,16),'green').save(self.photos/'document.pdf')
            doc=actions.list_whatsapp_files('documents','document',query='document')['files'][0]['file_id']
            self.assertEqual(send(file_ids=[doc])['state'],'sent')
            self.assertEqual(originals[3][1],[(self.photos/'document.pdf').read_bytes()])
            ffmpeg=shutil.which('ffmpeg')
            if ffmpeg and shutil.which('ffprobe'):
                movie=self.photos/'movie.mp4'
                subprocess.run([ffmpeg,'-nostdin','-v','error','-f','lavfi','-i','color=blue:size=32x32:duration=1',
                                '-codec:v','mpeg4',str(movie)],check=True,timeout=12)
                video=actions.list_whatsapp_files('documents','video')['files'][0]['file_id']
                self.assertEqual(send(text=exact,file_ids=[video,doc,photo])['state'],'sent')
                self.assertEqual(originals[-1],(exact,[movie.read_bytes(),(self.photos/'document.pdf').read_bytes(),
                                                    (self.photos/'test.png').read_bytes()]))
            self.assertEqual(len(originals),5 if ffmpeg and shutil.which('ffprobe') else 4)

    def test_new_contact_and_partial_grants_never_auto_send(self):
        self.enabled(); contact=self.pair()
        actions=self.actions()
        Image.new('RGB',(16,16),'red').save(self.photos/'one.png')
        Image.new('RGB',(16,16),'blue').save(self.photos/'two.png')
        ids=[f['file_id'] for f in self.connector.list_latest_photos()['files']]
        def submit(**fields):
            return actions.send_whatsapp('Jana',request_id=request_id(),**fields)
        with patch('app.personal_connector_send.PersonalWhatsAppSender.dispatch') as dispatch:
            self.assertEqual(submit(text='send_now',intent='send_now')['state'],'awaiting_confirmation')
            self._rule('wa_permission',recipient_id=contact['contact_id'],mode='auto',allow=['photo'])
            self.assertEqual(submit(photo_ids=ids[:1],intent='send_now')['state'],'awaiting_confirmation')
            self._rule('wa_master',enabled=True)
            for args in [dict(photo_ids=ids[:1]),dict(photo_ids=ids,intent='send_now'),
                         dict(photo_ids=ids[:1],text='caption',intent='send_now'),
                         dict(photo_ids=ids[:1],issued=self.now-5,intent='send_now')]:
                self.assertEqual(submit(**args)['state'],'awaiting_confirmation')
            self._rule('wa_permission',recipient_id=contact['contact_id'],mode='blocked',allow=[])
            self.assertCode('FORBIDDEN',lambda:submit(text='x',intent='send_now'))
            self.assertCode('FORBIDDEN',lambda:submit(text='x'))
            self.assertCode('INVALID_ARGUMENTS',lambda:actions.execute('wa_master',{'enabled':True}))
            dispatch.assert_not_called()

    def test_revocation_and_new_grant_do_not_reactivate_old_authorization(self):
        from app.personal_connector_send import PersonalWhatsAppSender
        c=self._auto(['text'])
        rid=request_id();draft=self.whatsapp.prepare(c['contact_id'],'test',[],rid,send_now=True)
        self.assertTrue(draft['preauthorized'])
        self._rule('wa_master',enabled=False)
        self._rule('wa_master',enabled=True)
        sink=Mock()
        self.assertCode('FORBIDDEN',lambda:PersonalWhatsAppSender(self.whatsapp,sink).dispatch(draft,rid))
        sink.assert_not_called()

    def test_document_grant_validation_and_signature_checks(self):
        self._auto(['document'])
        actions=self.actions()
        listing=lambda:actions.list_whatsapp_files('documents','document')
        self.assertCode('FILES_DISABLED',listing)
        self._rule('wa_directory',directory='documents',allow=['document'])
        (self.photos/'fake.pdf').write_bytes(b'Not a PDF')
        (self.photos/'private.txt').write_text('Text')
        (self.photos/'outside.txt').symlink_to(self.photos/'private.txt')
        (self.photos/'.hidden.txt').write_text('secret')
        files=listing()['files']
        self.assertEqual([f['name'] for f in files],['private.txt'])
        self.assertNotIn('Text',json.dumps(files))
        fid=files[0]['file_id']
        self.assertCode('INVALID_ARGUMENTS',lambda:actions.send_whatsapp('Jana',photo_ids=[fid],request_id=request_id()))
        self.assertCode('INVALID_ARGUMENTS',lambda:actions.list_whatsapp_files('documents','document',query='../'))
        self._rule('wa_directory',directory='documents',allow=[])
        self.assertCode('FILES_DISABLED',lambda:self.connector.verify_file(fid))
        self._rule('wa_directory',directory='documents',allow=['document'])
        self.assertCode('FORBIDDEN',lambda:self.connector.verify_file(fid))

    def test_auto_worker_lost_reply_restart_honors_verified_original_without_replay(self):
        from app.personal_connector_worker import ConnectorWorker
        self._auto(['text'])
        job={'id':request_id(),'kind':'send_whatsapp','args':{'request_id':request_id(),'contact_alias':'Jana',
             'text':'Žluťoučký 🦋\n\nPříloha','intent':'send_now'},'lease':request_id(),'expires_at':self.now+300}
        relay=Mock(); sink=Mock(return_value={'state':'sent','verified':True,'delivery_status':'read'})
        def call(path,body):
            if path=='claim':return {'job':job}
            if path=='result':raise TimeoutError()
            return {}
        relay.call.side_effect=call
        with patch('app.personal_connector_send.NativeWhatsAppTransport',return_value=sink):
            with self.assertRaises(TimeoutError):ConnectorWorker(relay,self.connector).once()
            relay.call.side_effect=lambda path,body:{'job':job} if path=='claim' else {}
            job['lease']=request_id()
            replay=ConnectorWorker(relay,self.connector).once()
            self.assertEqual(replay['state'],'sent')
            self.assertTrue(any(c.args[0]=='send-status' and c.args[1]['result']['delivery_status']=='read'
                                for c in relay.call.call_args_list))
            sink.assert_called_once()

    def test_inflight_worker_crash_cannot_repeat_an_external_effect(self):
        from app.personal_connector_worker import ConnectorWorker
        self._auto(['text'])
        job={'id':request_id(),'kind':'send_whatsapp','args':{'request_id':request_id(),'contact_alias':'Jana',
             'text':'Synthetic','intent':'send_now'},'lease':request_id(),'expires_at':self.now+300}
        sink=Mock(side_effect=SystemExit())
        relay=Mock()
        relay.call.side_effect=lambda method,_:{'job':job} if method=='claim' else {}
        with patch('app.personal_connector_send.NativeWhatsAppTransport',return_value=sink):
            with self.assertRaises(SystemExit):
                ConnectorWorker(relay,self.connector).once()
            job['lease']=request_id()
            replay=ConnectorWorker(relay,self.connector).once()
            self.assertEqual(replay['state'],'unknown')
            sink.assert_called_once()

    def test_automatic_rate_limit_and_duplicate_request_never_create_extra_sends(self):
        self._auto(['text'])
        sink=Mock(return_value={'state':'sent','verified':True})
        args=dict(contact_alias='Jana',text='Synthetic',intent='send_now')
        with patch('app.personal_connector_send.NativeWhatsAppTransport',return_value=sink):
            for _ in range(5):
                key=request_id()
                for attempt in range(2):
                    self.assertTrue(self.actions().send_whatsapp(**args,request_id=key)['send_verified'])
            self.assertCode('RATE_LIMIT',lambda:self.actions().send_whatsapp(**args,request_id=request_id()))
            self.assertEqual(sink.call_count,5)

    def test_missing_native_acceptance_identified_before_gui_or_side_effect(self):
        from app.personal_connector_send import NativeWhatsAppTransport, PersonalWhatsAppSender
        from app.personal_connector_worker import ConnectorWorker
        self._auto(['text'])
        t=NativeWhatsAppTransport(self.connector.private_root)
        t.binary.parent.mkdir(parents=True)
        t.binary.write_text('fixture')
        t.binary.chmod(0o700)
        rid=request_id()
        job={'id':request_id(),'kind':'send_whatsapp','args':{'request_id':rid,'contact_alias':'Jana',
             'text':'Synthetic','intent':'send_now'},'lease':request_id(),'expires_at':self.now+300}
        relay=Mock()
        relay.call.side_effect=lambda method,_:{'job':job} if method=='claim' else {}
        with patch('app.personal_connector_send.subprocess.run') as run:
            for _ in range(2):
                result=ConnectorWorker(relay,self.connector).once()
                self.assertEqual(result['state'],'failed')
                self.assertEqual(relay.call.call_args.args[0],'result')
                self.assertEqual(relay.call.call_args.args[1]['result']['error'],'ADAPTER_NOT_VERIFIED')
                job['lease']=request_id()
            run.assert_not_called()
        self.assertFalse(PersonalWhatsAppSender(self.whatsapp).status(rid)['recorded'])
        self.assertFalse((t.binary.parent/'acceptance.json').exists())

    def test_locked_or_unaccepted_adapter_and_expired_job_fail_closed(self):
        self._auto(['text'])
        args=dict(contact_alias='Jana',text='test',intent='send_now',request_id=request_id())
        sink=Mock();sink.available.return_value=False
        with patch('app.personal_connector_send.NativeWhatsAppTransport',return_value=sink):
            self.assertCode('GUI_UNAVAILABLE',lambda:self.actions().send_whatsapp(**args))
            self.assertEqual(self.actions().send_whatsapp(**args)['state'],'failed')
            self.assertCode('EXPIRED',lambda:self.actions().send_whatsapp(**{**args,'request_id':request_id()},deadline=self.now))
            sink.assert_not_called()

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
        self.assertCode('INVALID_ARGUMENTS',lambda:self.actions().send_whatsapp('Jana',' ',[],request_id()))

    def test_send_all_variants_keep_exact_text_review_and_no_replay(self):
        from app.personal_connector_send import PersonalWhatsAppSender
        from app.personal_connector_tools import send_whatsapp
        self.assertEqual(set(send_whatsapp.params_json_schema['required']), {'request_id','contact_alias'})
        _, ids, _ = self.prepared()
        text = '  Příliš žluťoučký kůň 🐎\n\nŽena 👩‍💻\n'
        actions = self.actions()
        for fields in ({'text':text}, {'photo_ids':ids}, {'text':text, 'photo_ids':ids}):
            with self.subTest(fields=sorted(fields)):
                rid = request_id()
                draft = actions.execute('send_whatsapp', {'contact_alias':'Jana','request_id':rid,**fields})
                self.assertEqual(draft, actions.send_whatsapp('Jana',fields.get('text',''),fields.get('photo_ids',[]),rid))
                self.assertEqual(draft['state'], 'awaiting_confirmation')
                self.assertEqual(self.whatsapp.preview(draft['draft_id'])['text'], fields.get('text',''))
                transport = Mock(return_value={'state':'sent','verified':True})
                sender = PersonalWhatsAppSender(self.whatsapp, transport)
                body = {'request_id':request_id(),'confirmed':True,'draft_id':draft['draft_id'],'digest':draft['digest']}
                self.assertCode('CONFIRMATION_REQUIRED',lambda:sender.confirm_send({**body,'confirmed':False}))
                self.assertCode('CONFLICT',lambda:sender.confirm_send({**body,'digest':'f'*64}))
                transport.assert_not_called()
                self.assertEqual(self.whatsapp.operation_status(rid)['delivery_state'],'awaiting_confirmation')
                first = sender.confirm_send(body)
                receipt = self.whatsapp.operation_status(rid)
                self.assertTrue(receipt['sent'])
                self.assertEqual(receipt['operation_id'],rid)
                self.assertEqual(receipt['delivery_state'],'sent')
                self.assertEqual(first['state'], 'sent')
                self.assertEqual(sender.confirm_send(body), first)
                self.assertEqual(sender.status(body['request_id']),first)
                self.assertCode('ALREADY_SENT_OR_UNKNOWN',lambda:sender.confirm_send({**body,'request_id':request_id()}))
                transport.assert_called_once()
                payload = transport.call_args.args[0]
                self.assertEqual(payload['text'], fields.get('text',''))
                self.assertEqual('file' in payload, 'photo_ids' in fields)
                self.assertEqual('sha256' in payload, 'photo_ids' in fields)
                if 'photo_ids' not in fields:
                    self.assertFalse((self.connector.private_root/'send-spool').exists())

    def test_send_rejects_bad_payloads_and_revoked_text_recipient(self):
        self.enabled()
        contact=self.pair()
        actions=self.actions()
        args={'contact_alias':'Jana','request_id':request_id()}
        for fields in ({},{'text':' \n'},{'text':None},{'text':'\x00'},{'text':'x'*4097},
                       {'text':'x','photo_ids':None},{'photo_ids':['a','b']},{'text':'x','confirmed':True}):
            self.assertCode('INVALID_ARGUMENTS',lambda:actions.execute('send_whatsapp',{**args,**fields}))
        self.assertCode('CONTACT_NOT_FOUND',lambda:actions.send_whatsapp('Unpaired','Text',request_id=request_id()))
        draft=actions.send_whatsapp('Jana','Text',request_id=request_id())
        self.whatsapp.deactivate_contact({'contact_id':contact['contact_id'],'confirmed':True,'request_id':request_id()})
        from app.personal_connector_send import PersonalWhatsAppSender
        transport=Mock()
        sender=PersonalWhatsAppSender(self.whatsapp,transport)
        body={'request_id':request_id(),'confirmed':True,'draft_id':draft['draft_id'],'digest':draft['digest']}
        self.assertCode('CONTACT_CHANGED',lambda:sender.confirm_send(body))
        self.assertEqual(self.whatsapp.operation_status(draft['operation_id'])['delivery_state'],'failed')
        transport.assert_not_called()

    def test_text_failed_before_send_and_unknown_after_send_do_not_retry(self):
        from app.personal_connector_send import PersonalWhatsAppSender
        self.enabled(); self.pair()
        for reply,expected in [({'state':'failed','send_attempted':False},'failed'),
                               ({'state':'failed'},'unknown'),({'state':'sent','verified':False},'unknown')]:
            draft=self.actions().send_whatsapp('Jana','Zpráva 🐾',request_id=request_id())
            transport=Mock(return_value=reply)
            sender=PersonalWhatsAppSender(self.whatsapp,transport)
            body={'request_id':request_id(),'confirmed':True,'draft_id':draft['draft_id'],'digest':draft['digest']}
            for _ in range(2):
                result=sender.confirm_send(body)
                self.assertEqual(result['state'],expected)
                self.assertFalse(result['retry_allowed'])
            transport.assert_called_once()

    def test_cancelled_text_reports_failure_without_sending(self):
        from app.personal_connector_worker import ConnectorWorker
        self.enabled(); self.pair()
        job={'id':request_id(),'kind':'send_whatsapp','args':{'contact_alias':'Jana','text':'Text','request_id':request_id()},
             'expires_at':self.now+300,'lease':request_id()}
        relay=Mock()
        relay.call.side_effect=lambda method,_: {'job':job} if method=='claim' else {}
        worker=ConnectorWorker(relay,self.connector)
        worker.once()
        result=relay.call.call_args.args[1]['result']
        self.whatsapp.cancel({'request_id':request_id(),'confirmed':True,'draft_id':result['draft_id']})
        relay.call.side_effect=lambda *_:{}
        worker.once()
        relay.call.assert_any_call('send-status',{'job_id':job['id'],'result':{
            'state':'cancelled','error':'CANCELLED','sent':False,'retry_allowed':False}})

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


    def _installed_senders(self, *, photo=True):
        import hashlib
        from app.personal_connector_send import NativeWhatsAppTransport
        t = NativeWhatsAppTransport(self.connector.private_root)
        t.binary.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        def install(binary, receipt, **flags):
            binary.write_bytes(binary.name.encode())
            binary.chmod(0o700)
            receipt.write_text(json.dumps(dict(binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
                whatsapp_version='fixture',autonomous_verified=True,**flags)))
            receipt.chmod(0o600)
        install(t.binary,t.binary.with_name('acceptance.json'),text_composer_verified=True)
        if photo:
            install(t.photo_binary,t.photo_proof,scope='single_photo',attachment_preview_verified=True)
        return t

    def test_capture_access_is_checked_before_clipboard_and_does_not_block_text(self):
        from types import SimpleNamespace
        sender=self._installed_senders()
        status=dict(whatsapp_version='fixture',app_running=True,ax_trusted=True,session_ready=True,
                    photo_capture_ready=False)
        with patch('app.personal_connector_send.subprocess.run',
                   return_value=SimpleNamespace(returncode=0,stdout=json.dumps(status))) as run:
            self.assertCode('ATTACHMENT_PICTURE',lambda:sender.require_ready(extra=['autonomous']))
            self.assertEqual(sender.require_ready(text_only=True,extra=['autonomous']),'fixture')
            self.assertTrue(all(call.args[0][-1]=='--preflight' for call in run.call_args_list))

    def test_separate_photo_receipt_routes_import_and_preserves_old_failure(self):
        import io
        from app import personal_connector_import as inbox
        self._auto(['text','photo'])
        self._rule('wa_directory',directory='chatgpt',allow=['photo'])
        with self.connector._db() as db:
            epoch=inbox.permission(self.connector._config(db))['epoch']
        actions=self.actions()
        t=self._installed_senders(photo=False)
        status=dict(whatsapp_version='fixture',app_running=True,ax_trusted=True,session_ready=True)
        data=io.BytesIO()
        Image.new('RGB',(16,16),'green').save(data,'PNG')
        src=dict(file_id='file_mock', download_url='https://files.oaiusercontent.com/file_mock?sig=synthetic',
                 mime_type='image/png', file_name='a.png')
        def imported():
            with patch.object(inbox,'_download',return_value=(data.getvalue(),'image/png')):
                return inbox.ingest(self.whatsapp,dict(file=src,contact_alias='Jana',epoch=epoch,
                                     expected_sha256=''),self.now+120)['file_id']
        invoked=[]
        def process(argv,**kwargs):
            if argv[1:]==['--preflight']:
                return Mock(returncode=0,stdout=json.dumps(status))
            payload=json.loads(kwargs['input'])
            if 'file' in payload:
                self.assertEqual(Path(payload['file']).read_bytes(),data.getvalue())
            invoked.append((Path(argv[0]),payload['text']))
            return Mock(returncode=0,stdout=json.dumps(dict(state='failed',send_attempted=False)))
        def send(key,text,token=None):
            return actions.send_whatsapp('Jana',text=text,file_ids=[token] if token else [],
                                         request_id=key,intent='send_now')
        text='Příliš žluťoučký.\n\n😀'
        with patch('app.personal_connector_send.subprocess.run',side_effect=process):
            first=request_id(),text,imported()
            self.assertFalse(actions.whatsapp_status()['photo_adapter_ready'])
            self.assertCode('ADAPTER_NOT_VERIFIED',lambda:send(*first))
            self._installed_senders()
            ready=actions.whatsapp_status()
            self.assertTrue(ready['photo_adapter_ready'] and ready['text_adapter_ready'])
            self.assertEqual(send(*first)['state'],'failed')
            self.assertEqual(invoked,[])
            for caption in (text,''):
                arg=request_id(),caption,imported()
                self.assertEqual(send(*arg)['state'],'failed')
                self.assertFalse(send(*arg)['retry_allowed'])
            send(request_id(),text)
        self.assertEqual(invoked,[(t.photo_binary,text),(t.photo_binary,''),(t.binary,text)])

    def test_photo_slot_cannot_authorize_another_mode_or_fall_back_on_damage(self):
        t=self._installed_senders()
        status=dict(whatsapp_version='fixture',app_running=True,ax_trusted=True,session_ready=True)
        proof=json.loads(t.photo_proof.read_text())
        with patch('app.personal_connector_send.subprocess.run',
                   return_value=Mock(returncode=0,stdout=json.dumps(status))) as run:
            for kind in ('group','video','document','multiple'):
                self.assertFalse(t.available(extra=['autonomous',kind]))
            self.assertFalse(t.available(text_only=True,extra=['group']))
            run.assert_not_called()
            self.assertTrue(t.available(extra=['autonomous']))
            legacy=t.binary.with_name('acceptance.json')
            legacy.write_text(json.dumps(dict(json.loads(legacy.read_text()),attachment_preview_verified=True)))
            for update in (dict(scope='text'),dict(binary_sha256='wrong'),dict(whatsapp_version='other'),
                           dict(autonomous_verified=False),dict(attachment_preview_verified=False)):
                t.photo_proof.write_text(json.dumps({**proof,**update}))
                self.assertFalse(t.available(extra=['autonomous']))
                self.assertTrue(t.available(text_only=True,extra=['autonomous']))
            t.photo_proof.write_text(json.dumps(proof))
            t.photo_proof.chmod(0o644)
            self.assertFalse(t.available())
            t.photo_proof.chmod(0o600)
            other=t.photo_binary.with_suffix('.copy')
            t.photo_binary.rename(other)
            self.assertFalse(t.available())
            t.photo_binary.symlink_to(other)
            self.assertFalse(t.available())
            self.assertTrue(t.available(text_only=True))

    def test_photo_preflight_detects_a_changed_binary_before_launch(self):
        t=self._installed_senders()
        def change(argv,**kwargs):
            self.assertEqual(argv,[str(t.photo_binary),'--preflight'])
            t.photo_binary.write_bytes(b'changed')
            return Mock(returncode=0,stdout=json.dumps(dict(whatsapp_version='fixture',app_running=True,
                                                            ax_trusted=True,session_ready=True)))
        with patch('app.personal_connector_send.subprocess.run',side_effect=change) as run:
            self.assertCode('ADAPTER_NOT_VERIFIED',lambda:t(dict(file='fixture.png',requirements=['autonomous'])))
            run.assert_called_once()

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
            self.assertFalse(transport.available(text_only=True))
            status.update(app_running=False,can_launch=True)
            self.assertTrue(transport.available())
            proof['text_composer_verified']=True
            (transport.binary.parent/'acceptance.json').write_text(json.dumps(proof))
            self.assertTrue(transport.available(text_only=True))
            proof['autonomous_verified']=True
            (transport.binary.parent/'acceptance.json').write_text(json.dumps(proof))
            check=lambda:transport.require_ready(text_only=True,extra=['autonomous'])
            self.assertCode('MAC_SESSION_UNAVAILABLE',check)
            status['session_ready']=True
            check()
            self.assertCode('ADAPTER_NOT_VERIFIED',lambda:transport.require_ready(text_only=True,extra=['group']))
            status['ax_trusted']=False;self.assertFalse(transport.available())
            self.assertCode('ACCESSIBILITY_UNAVAILABLE',check)
            self.assertFalse(transport.available(text_only=True))
            status['ax_trusted']=True;status['whatsapp_version']='fixture-2';self.assertFalse(transport.available())
            self.assertCode('ADAPTER_NOT_VERIFIED',check)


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

    def test_group_needs_separate_send_grant_and_unchanged_members(self):
        from app.personal_connector_actions import PersonalConnectorActions
        from app.personal_connector_policy import control
        from app.personal_connector_search import group_options
        self.group_fixture()
        choice=next(g for g in group_options(self.connector)['groups'] if g['title']=='Outside')
        self.grant(selection=choice['selection'])
        gid=self.wa.state()['search_groups'][0]['group_id']
        def send():
            return PersonalConnectorActions(self.connector).send_whatsapp('Team',text='x',request_id=request_id(),intent='send_now')
        with self.assertRaises(ConnectorError):send()
        control(self.wa,dict(action='wa_permission',mode='auto',recipient_id=gid,allow=['text'],confirmed=True,request_id=request_id()))
        control(self.wa,dict(action='wa_master',enabled=True,confirmed=True,request_id=request_id()))
        sink=Mock(return_value={'state':'sent','verified':True})
        with patch('app.personal_connector_send.NativeWhatsAppTransport',return_value=sink):
            self.assertEqual(send()['state'],'sent')
            self.assertEqual(sink.call_args.args[0]['group'],'Outside')
            self.db.execute("UPDATE ZWAGROUPMEMBER SET ZMEMBERJID='changed@lid' WHERE ZCHATSESSION=4")
            self.db.commit()
            with self.assertRaises(ConnectorError):send()
            sink.assert_called_once()

    def test_untitled_group_pins_roster_and_keeps_alias_out_of_adapter(self):
        from app.personal_connector_actions import PersonalConnectorActions
        from app.personal_connector_policy import control
        self.group_fixture()
        self.grant()
        gid=self.wa.state()['search_groups'][0]['group_id']
        actions=PersonalConnectorActions(self.connector)
        def send(rid):
            return actions.send_whatsapp('Team',text='Čau 🙂',request_id=rid,intent='send_now')
        with self.assertRaises(ConnectorError):
            send(request_id())
        control(self.wa,dict(action='wa_permission',mode='auto',recipient_id=gid,allow=['text'],
                             confirmed=True,request_id=request_id()))
        control(self.wa,dict(action='wa_master',enabled=True,confirmed=True,request_id=request_id()))
        draft=self.wa.prepare(gid,'test',[],request_id())
        self.assertEqual(draft['recipient']['display_name'],'Team')
        self.assertEqual(draft['recipient']['members'],3)
        self.assertNotIn('@g.us',json.dumps(draft))
        sink=Mock(return_value={'state':'sent','verified':True})
        with patch('app.personal_connector_send.NativeWhatsAppTransport',return_value=sink):
            rid=request_id()
            self.assertEqual(send(rid)['state'],'sent')
            self.assertEqual(send(rid)['state'],'sent')
            payload=sink.call_args.args[0]
            self.assertEqual((payload['group'],payload['group_id']),('','12345-67@g.us'))
            self.assertEqual(payload['requirements'],['autonomous','group'])
            self.assertNotIn('Team',json.dumps(payload))
            self.db.execute("UPDATE ZWAGROUPMEMBER SET ZMEMBERJID='99999@lid' WHERE Z_PK=12")
            self.db.commit()
            with self.assertRaises(ConnectorError) as changed:
                send(request_id())
            self.assertEqual(changed.exception.code,'CONTACT_CHANGED')
            self.db.execute("UPDATE ZWAGROUPMEMBER SET ZMEMBERJID='12346@lid' WHERE Z_PK=12")
            self.db.execute("UPDATE ZWACHATSESSION SET ZPARTNERNAME='Renamed' WHERE Z_PK=3")
            self.db.commit()
            with self.assertRaises(ConnectorError) as renamed:
                send(request_id())
            self.assertEqual(renamed.exception.code,'CONTACT_CHANGED')
            sink.assert_called_once()

    def test_untitled_group_rejects_duplicate_roster_missing_or_ambiguous_members(self):
        from app.personal_connector_policy import control
        self.group_fixture()
        self.grant()
        gid=self.wa.state()['search_groups'][0]['group_id']
        def reject():
            with self.assertRaises(ConnectorError) as problem:
                control(self.wa,dict(action='wa_permission',mode='auto',recipient_id=gid,allow=['text'],
                                     confirmed=True,request_id=request_id()))
            self.assertEqual(problem.exception.code,'AMBIGUOUS_CONTACT')
            self.assertNotIn(gid,self.wa.state()['send_policy']['recipients'])
        for value in (None,'12345@lid','invalid'):
            self.db.execute("UPDATE ZWAGROUPMEMBER SET ZMEMBERJID=? WHERE Z_PK=12",(value,))
            self.db.commit()
            reject()
        self.db.executescript("""
            UPDATE ZWAGROUPMEMBER SET ZMEMBERJID='12346@lid' WHERE Z_PK=12;
            UPDATE ZWACHATSESSION SET ZPARTNERNAME=NULL WHERE Z_PK=4;
            UPDATE ZWAGROUPMEMBER SET ZISACTIVE=0 WHERE ZCHATSESSION=4;
            INSERT INTO ZWAGROUPMEMBER SELECT Z_PK+100,4,1,ZMEMBERJID,NULL,NULL
                FROM ZWAGROUPMEMBER WHERE ZCHATSESSION=3 AND ZISACTIVE=1;
        """)
        reject()
        self.db.execute("UPDATE ZWACHATSESSION SET ZPARTNERNAME='Same' WHERE Z_PK IN (3,4)")
        self.db.commit()
        reject()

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

    def test_history_diagnostics_compare_raw_and_visible_counts_and_local_state(self):
        from app.personal_connector_history import diagnose
        self.media_fixture()
        self.toggle(self.gid)
        self.db.execute("UPDATE ZWAMEDIAITEM SET ZVCARDSTRING='application/was' WHERE Z_PK=77")
        self.db.commit()
        payload=dict(action='history_diagnostics',from_date='2001-01-01',to_date='2001-01-01')
        data=diagnose(self.connector,payload)
        self.assertFalse(data['complete_history'])
        self.assertFalse(data['iphone_compared'])
        results={r['alias']:r for r in data['chats']}
        self.assertEqual(set(results),{'Team','Fixture'})
        self.assertIsNone(results['Fixture']['media'])
        self.assertGreater(results['Fixture']['raw_text']['records'],results['Fixture']['text']['records'])
        group=results['Team']
        self.assertEqual(group['text']['in_period'],group['text']['records'])
        self.assertEqual(group['media']['video']['searchable'],1)
        self.assertEqual(group['media']['video']['bad_link'],1)
        self.assertEqual(group['media']['video']['no_path'],2)
        self.assertEqual(group['media']['photo']['local'],1)
        self.assertEqual(group['media']['photo']['local_in_period'],1)
        self.assertEqual(group['media']['audio']['searchable'],0)
        self.assertTrue(group['rows']['first'].endswith('+01:00'))
        for secret in ('Media/','private','12345@','report.pdf','@g.us','snippet','local.jpg','message_id'):
            self.assertNotIn(secret,json.dumps(data))
        none=diagnose(self.connector,dict(payload,from_date='2023-01-01',to_date='2024-08-31'))
        self.assertTrue(all(c['rows']['records'] and not c['rows']['in_period'] for c in none['chats']))
        for extra in ({'all_allowed':True},{'from_date':'2024-02-31'},{'to_date':None},{'path':'file'}):
            with self.assertRaises(ConnectorError): diagnose(self.connector,{**payload,**extra})

    def test_history_diagnostics_reject_revocation_during_file_check(self):
        from app import personal_connector_history as history
        self.media_fixture()
        self.toggle(self.gid)
        def revoke(*args):
            self.toggle(self.gid,False)
        with patch.object(history,'local_stamp',side_effect=revoke),self.assertRaises(ConnectorError):
            history.diagnose(self.connector,dict(action='history_diagnostics'))

    def export_fixture(self):
        from app.personal_connector_archive import archive_control
        self.media_fixture()
        self.toggle(self.gid)
        self.toggle(self.cid)
        self.export=self.store.parent/'iPhone.zip'
        self.txt=self.store.parent/'_chat.txt'
        self.content=('[10. 4. 2023 08:04:00] Test: Žlutý archiv\nDruhý řádek\n'
                      '[10. 4. 2023 08:05:00] Eva: ‎<příloha: snímek.jpg> Modrá brána\n'
                      '[10. 4. 2023 08:06:00] Test: <attached: voice.opus>\n'
                      '[10. 4. 2023 08:07:00] Test: <attached: soubor.pdf>\n'
                      '[10. 4. 2023 08:09:00] Test: <attached: nedostupny.mov>\n')
        self.txt.write_text(self.content)
        self.local=lambda **data: archive_control(self.connector,data)
        self.save_archive=lambda plan:self.local(action='archive_import',token=plan['token'],confirmed=True)
        self.write_zip()

    def write_zip(self,extra=None):
        import zipfile
        with zipfile.ZipFile(self.export,'w') as archive:
            archive.writestr('_chat.txt',self.content)
            archive.write(self.image,'snímek.jpg')
            archive.writestr('voice.opus',b'fixture')
            archive.writestr('soubor.pdf',b'Synthetic document')
            archive.writestr('other.png',b'unrelated')
            for name in extra or []: archive.writestr(name,b'test')

    def check_export(self,path,alias='Team',me='',external=False):
        with patch('app.personal_connector_archive._pick',return_value=path):
            return self.local(action='archive_plan',alias=alias,order='dmy',me=me,external=external)

    def use_default_archive(self):
        support=Path.home()/'Library/Application Support'
        support.mkdir(parents=True,exist_ok=True)
        default=PersonalConnector()
        self.assertEqual(default.archive_root,support/'SamanthaWhatsApp/Archive')
        self.assertNotEqual(default.archive_root,default.private_root)
        self.connector.archive_root=default.archive_root
        return default.archive_root

    def test_default_archive_outside_project_is_private_and_reopens(self):
        from app.personal_connector_archive import fetch,permitted
        self.export_fixture()
        root=self.use_default_archive()
        state=self.connector.private_root
        grant=permitted(self.connector,'Team')
        plan=self.check_export(self.export)
        self.assertFalse(root.exists())
        self.assertEqual(self.save_archive(plan)['added'],5)
        self.assertFalse((state/'whatsapp-history.sqlite3').exists())
        self.assertFalse((state/'Samantha-WhatsApp').exists())
        self.assertTrue((state/'state.sqlite3').is_file())
        for path in (root,root/'whatsapp-history.sqlite3',root/'Samantha-WhatsApp'):
            self.assertEqual(path.stat().st_mode & 0o077,0)
        other=PersonalConnector(state)
        other.archive_root=PersonalConnector().archive_root
        self.assertEqual(len(fetch(other,grant,False)),1)
        media=fetch(other,grant,True)
        self.assertEqual(len(media),4)
        self.assertEqual({r['location']['folder'] for r in media if r.get('sha')},{str(root)})
        self.assertEqual(self.save_archive(self.check_export(self.export))['unchanged'],5)
        pic=self.media(contact_alias='Team',media_type='photo',keywords=['brana'])['matches'][0]
        self.assertEqual(self.preview(pic['media_id'])['source'],'iphone_zip')

    def test_archive_never_falls_back_to_old_history_or_follows_links(self):
        from app.personal_connector_archive import fetch,permitted
        self.export_fixture()
        root=self.use_default_archive()
        grant=permitted(self.connector,'Team')
        self.assertEqual(fetch(self.connector,grant,True),[])
        plan=self.check_export(self.export)
        root.parent.symlink_to(self.connector.private_root,target_is_directory=True)
        with self.assertRaises(ConnectorError): self.save_archive(plan)
        with self.assertRaises(ConnectorError): self.check_export(self.export)
        self.assertFalse((self.connector.private_root/'Archive').exists())

    def test_legacy_history_needs_an_explicit_move(self):
        from app.personal_connector_archive import fetch,permitted
        self.export_fixture()
        self.save_archive(self.check_export(self.export))
        old=self.connector.private_root/'whatsapp-history.sqlite3'
        old_bytes=old.read_bytes()
        root=self.use_default_archive()
        with self.assertRaises(ConnectorError): self.check_export(self.export)
        with self.assertRaises(ConnectorError): fetch(self.connector,permitted(self.connector,'Team'),False)
        self.assertEqual(old.read_bytes(),old_bytes)
        self.assertFalse(root.exists())

    @unittest.skipUnless(__import__('sys').platform=='darwin','macOS exclusive move')
    def test_move_only_history_revalidates_hashes_and_keeps_permissions_and_previews(self):
        import os
        from app import personal_connector_archive_move as mover
        from app.personal_connector_archive import permitted,fetch
        self.export_fixture()
        self.save_archive(self.check_export(self.export))
        grant=permitted(self.connector,'Team')
        source=self.connector.private_root
        state=(source/'state.sqlite3').stat().st_ino
        old=next((source/'Samantha-WhatsApp').iterdir())
        old.chmod(0o600)
        inode=old.stat().st_ino
        root=self.use_default_archive()
        plan=mover.preview(self.connector,'Team')
        self.assertFalse(root.exists())
        for expected,confirmation in ((plan,'ano'),(dict(plan,records=6),mover.CONFIRMATION)):
            with self.assertRaises(ConnectorError): mover.move(self.connector,'Team',expected,confirmation)
        self.assertTrue(old.is_file())
        self.assertFalse(root.exists())
        result=mover.move(self.connector,'Team',plan,mover.CONFIRMATION)
        self.assertEqual(result,dict(records=5,files=3,unique=3))
        self.assertFalse(os.path.lexists(source/'whatsapp-history.sqlite3'))
        self.assertFalse(os.path.lexists(source/'Samantha-WhatsApp'))
        self.assertEqual((root/'Samantha-WhatsApp'/old.name).stat().st_ino,inode)
        self.assertEqual((source/'state.sqlite3').stat().st_ino,state)
        self.assertEqual(permitted(self.connector,'Team'),grant)
        self.assertEqual(len(fetch(self.connector,grant,False)),1)
        row=self.media(contact_alias='Team',media_type='photo',keywords=['brana'])['matches'][0]
        self.assertTrue(row['available_locally'])
        self.assertEqual(self.preview(row['media_id'])['source'],'iphone_zip')
        self.assertEqual(self.save_archive(self.check_export(self.export))['unchanged'],5)
        with self.assertRaises(ConnectorError): mover.move(self.connector,'Team',plan,mover.CONFIRMATION)

    def test_move_rejects_replaced_bytes_even_with_matching_size_and_mtime(self):
        import os
        from app import personal_connector_archive_move as mover
        self.export_fixture()
        self.save_archive(self.check_export(self.export))
        source=self.connector.private_root
        old=next((source/'Samantha-WhatsApp').iterdir())
        root=self.use_default_archive()
        plan=mover.preview(self.connector,'Team')
        info=old.stat()
        old.write_bytes(b'X'*info.st_size)
        os.utime(old,ns=(info.st_atime_ns,info.st_mtime_ns))
        with self.assertRaises(ConnectorError): mover.move(self.connector,'Team',plan,mover.CONFIRMATION)
        self.assertTrue(old.exists())
        self.assertFalse(root.exists())

    def test_move_rejects_another_chat_or_an_unrelated_file(self):
        from app import personal_connector_archive_move as mover
        self.export_fixture()
        self.save_archive(self.check_export(self.export))
        root=self.use_default_archive()
        with self.assertRaises(ConnectorError): mover.preview(self.connector,'Fixture')
        other=self.connector.private_root/'Samantha-WhatsApp'/'other'
        other.write_bytes(b'unrelated')
        with self.assertRaises(ConnectorError): mover.preview(self.connector,'Team')
        self.assertTrue(other.is_file())
        self.assertFalse(root.exists())

    def test_first_archive_plan_rejects_directory_substitution(self):
        self.export_fixture()
        root=self.use_default_archive()
        plan=self.check_export(self.export)
        root.mkdir(parents=True,mode=0o700)
        with self.assertRaises(ConnectorError): self.save_archive(plan)
        self.assertEqual(list(root.iterdir()),[])
        plan=self.check_export(self.export)
        root.rename(root.with_name('original'))
        root.mkdir(mode=0o700)
        with self.assertRaises(ConnectorError): self.save_archive(plan)
        self.assertEqual(list(root.iterdir()),[])

    def test_import_incremental_text_zip_and_live_search(self):
        from app.personal_connector_history import diagnose
        self.export_fixture()
        plan=self.check_export(self.txt,me='Test')
        self.assertEqual((plan['records'],plan['media_records'],plan['files']),(5,4,0))
        self.assertFalse((self.connector.private_root/'whatsapp-history.sqlite3').exists())
        self.assertEqual(self.save_archive(plan)['added'],5)
        with self.assertRaises(ConnectorError): self.save_archive(plan)
        plan=self.check_export(self.export,me='Test')
        self.assertEqual((plan['files'],plan['unreferenced']),(3,1))
        saved=self.save_archive(plan)
        self.assertEqual((saved['added'],saved['updated'],saved['unchanged']),(0,3,2))
        again=self.save_archive(self.check_export(self.export,me='Test'))
        self.assertEqual((again['added'],again['updated'],again['unchanged']),(0,0,5))
        self.assertEqual(len(list((self.connector.private_root/'Samantha-WhatsApp').iterdir())),3)
        query=dict(keywords=['zluty','druhy'],operator='AND',author='Já',from_time='08:04',to_time='08:04')
        data=self.query(contact_alias='Team',**query)
        self.assertEqual(data['total_matches'],1)
        self.assertFalse(data['complete_history'])
        self.assertIn('Druhý řádek',data['matches'][0]['snippet'])
        self.assertIn('coverage_limit',data['matches'][0])
        self.assertEqual(self.search(**query)['total_matches'],0)
        data=self.media(contact_alias='Team',keywords=['zluty','brana'],operator='AND',
                        media_type='photo',min_bytes=100,max_bytes=self.image.stat().st_size)
        self.assertEqual(data['total_matches'],1)
        row=data['matches'][0]
        self.assertEqual(row['source'],'iphone_zip')
        self.assertEqual(row['nearby_match']['relative_seconds'],-60)
        self.assertEqual(row['file_name'],'snímek.jpg')
        self.assertEqual(row['sender'],'Eva')
        self.assertTrue(row['available_locally'])
        self.assertNotIn('private metadata',json.dumps(row))
        self.assertEqual(self.preview(row['media_id'])['source'],'iphone_zip')
        with self.assertRaises(ConnectorError): self.preview(row['media_id'],'Fixture')
        self.assertEqual(self.media(contact_alias='Team',media_type='audio',from_date='2023-01-01')['matches'][0]['mime_type'],'audio/ogg')
        self.assertEqual(self.media(contact_alias='Team',keywords=['soubor'],media_type='document')['total_matches'],1)
        missing=self.media(contact_alias='Team',keywords=['nedostupny'])['matches'][0]
        self.assertFalse(missing['available_locally'])
        self.assertNotIn('media_id',missing)
        self.assertEqual(self.media(contact_alias='Team',keywords=['nedostupny'],local_only=True)['total_matches'],0)
        report=diagnose(self.connector,dict(action='history_diagnostics',from_date='2023-01-01',to_date='2023-12-31'))
        group=next(c for c in report['chats'] if c['alias']=='Team')
        self.assertEqual(group['imports']['media']['in_period'],4)
        self.assertEqual(group['rows']['in_period'],0)
        self.assertEqual(self.media(contact_alias='Fixture',media_type='photo',keywords=['brana'])['total_matches'],0)

    def test_export_rejects_malformed_members_and_missing_permission(self):
        import stat,zipfile
        from app.personal_connector_export import parse_text
        self.export_fixture()
        for names in (['../src'],['TEST.jpg','test.jpg'],['/private.txt'],['dir/../src']):
            self.write_zip(names)
            with self.assertRaises(ConnectorError): self.check_export(self.export)
        entry=zipfile.ZipInfo('link')
        entry.external_attr=(stat.S_IFLNK|0o777)<<16
        self.write_zip([entry])
        with self.assertRaises(ConnectorError): self.check_export(self.export)
        self.write_zip()
        self.toggle(self.gid,False)
        with self.assertRaises(ConnectorError): self.check_export(self.export)
        with self.assertRaises(ConnectorError): self.check_export(self.export,alias='No chat')
        with self.assertRaises(ConnectorError): self.local(action='archive_plan',path=str(self.export))
        with self.assertRaises(ConnectorError): self.actions.execute('archive_import',{})
        for content in [b'no export',b'\xff',b'[31.02.2024 12:00] Test: invalid']:
            with self.assertRaises(ConnectorError): parse_text(content)
        rows,_,_=parse_text(b'[04/30/24, 9:15:00 PM] Test: English','mdy')
        self.assertEqual(rows[0]['body'],'English')

    def test_captioned_omissions_are_media_without_guessing_from_prose(self):
        from app.personal_connector_export import parse_text
        self.export_fixture()
        self.txt.write_text(
            '[10. 4. 2023 08:04:00] Eva: \u200ePrvní řádek\nDruhá věta \u200evideo vynecháno\n\n'
            '[10. 4. 2023 08:05:00] Eva: Na louce \u200eobrázek vynechán\n'
            '[10. 4. 2023 08:06:00] Test: Zápis \u200edokument vynechán\n'
            '[10. 4. 2023 08:07:00] Test: Text \u200f<voice message omitted>\n'
            '[10. 4. 2023 08:08:00] Test: Proč je v textu video vynecháno\n'
            '[10. 4. 2023 08:09:00] Test: \u200eVideo vynecháno včera\n'
            '[10. 4. 2023 08:10:00] Eva: <příloha: film.mov>\n')
        rows,_,_=parse_text(self.txt.read_bytes())
        self.assertEqual([r['kind'] for r in rows],['video','photo','document','audio','text','text','video'])
        self.assertEqual([r['body'] for r in rows[:4]],['První řádek\nDruhá věta','Na louce','Zápis','Text'])
        plan=self.check_export(self.txt)
        self.assertEqual((plan['media_records'],plan['omitted'],plan['missing_files'],plan['files']),(5,4,1,0))
        self.save_archive(plan)
        result=self.media(contact_alias='Team',media_type='video',keywords=['druha veta'],context_minutes=0)
        self.assertEqual(result['total_matches'],1)
        self.assertFalse(result['matches'][0]['available_locally'])
        self.assertNotIn('media_id',result['matches'][0])
        self.assertEqual(self.query(contact_alias='Team',keywords=['druha veta'])['total_matches'],0)

    def test_zip_utf8_without_flag_requires_one_safe_matching_reference(self):
        import unicodedata,zipfile
        self.export_fixture()
        class NoFlag(zipfile.ZipInfo):
            def _encodeFilenameFlags(self):
                return self.filename.encode('utf-8'),self.flag_bits & ~0x800
        nfd=unicodedata.normalize('NFD','snímek.jpg')
        literal=nfd.encode().decode('cp437')
        def fixture(refs,extra=False):
            with zipfile.ZipFile(self.export,'w') as archive:
                archive.writestr('_chat.txt',''.join(
                    f'[10. 4. 2023 08:05:00] Eva: <příloha: {name}>\n' for name in refs))
                archive.writestr(NoFlag('media/'+nfd),self.image.read_bytes())
                if extra:
                    archive.writestr('snímek.jpg',b'other')
            with zipfile.ZipFile(self.export) as archive:
                self.assertEqual(archive.namelist()[1],'media/'+literal)
        fixture(['snímek.jpg'])
        plan=self.check_export(self.export)
        self.assertEqual((plan['files'],plan['missing_files'],plan['unreferenced']),(1,0,0))
        self.assertEqual(self.save_archive(plan)['files_checked'],1)
        self.assertEqual(self.save_archive(self.check_export(self.export))['unchanged'],1)
        hit=self.media(contact_alias='Team',media_type='photo',keywords=['snimek'])['matches'][0]
        self.assertEqual(hit['file_name'],'snímek.jpg')
        self.assertEqual(self.preview(hit['media_id'])['source'],'iphone_zip')
        fixture([literal])
        self.assertEqual(self.check_export(self.export)['files'],1)
        fixture(['snímek.jpg',literal])
        with self.assertRaises(ConnectorError): self.check_export(self.export)
        fixture(['snímek.jpg'],extra=True)
        with self.assertRaises(ConnectorError): self.check_export(self.export)

    def test_imported_photo_caption_can_locate_only_a_nearby_video_in_scope(self):
        self.export_fixture()
        self.content=('[10. 4. 2023 23:56:00] Eva: <příloha: snímek.jpg> Na výletě s dědou\n'
                      '[11. 4. 2023 00:01:00] Eva: <příloha: ukazka.mp4>\n'
                      '[11. 4. 2023 00:30:00] Eva: Video vynecháno\n')
        self.write_zip(['ukazka.mp4'])
        self.save_archive(self.check_export(self.export))
        self.txt.write_text('[11. 4. 2023 00:01:00] Test: Video vynecháno\n')
        self.save_archive(self.check_export(self.txt,alias='Fixture'))
        query=dict(all_allowed=True,media_type='video',keywords=['děda'],from_date='2023-04-10',to_date='2023-04-11')
        result=self.media(**query,context_minutes=5)
        self.assertEqual(result['total_matches'],1)
        row=result['matches'][0]
        self.assertEqual(row['chat_alias'],'Team')
        self.assertEqual(row['nearby_match'],dict(relative_seconds=-300,matched_terms=['děda']))
        self.assertEqual(row['direct_matches'],{})
        self.assertNotIn('výletě',json.dumps(result,ensure_ascii=False))
        self.assertEqual(self.media(**query,context_minutes=4)['total_matches'],0)
        self.assertEqual(self.media(**query,context_minutes=0)['total_matches'],0)
        self.assertEqual(self.media(**dict(query,from_date='2023-04-11'))['total_matches'],0)
        self.toggle(self.gid,False)
        self.assertEqual(self.media(**query)['total_matches'],0)

    def test_archive_rechecks_source_consent_and_revoked_token(self):
        self.export_fixture()
        plan=self.check_export(self.txt)
        self.txt.write_text(self.content+'x')
        with self.assertRaises(ConnectorError): self.save_archive(plan)
        plan=self.check_export(self.export)
        with self.assertRaises(ConnectorError): self.local(action='archive_import',token=plan['token'],confirmed=False)
        self.toggle(self.gid,False)
        self.toggle(self.gid)
        with self.assertRaises(ConnectorError): self.save_archive(plan)
        self.save_archive(self.check_export(self.export))
        args=dict(contact_alias='Team',media_type='photo',keywords=['brana'])
        token=self.media(**args)['matches'][0]['media_id']
        self.toggle(self.gid,False)
        self.toggle(self.gid)
        with self.assertRaises(ConnectorError): self.preview(token)
        self.assertEqual(self.media(**args)['total_matches'],0)
        self.revoke()
        self.grant()
        self.assertEqual(self.query(contact_alias='Team',keywords=['druhy'])['total_matches'],0)

    def archived_picture(self):
        from app.personal_connector_archive import fetch,permitted
        self.export_fixture()
        self.save_archive(self.check_export(self.export))
        grant=permitted(self.connector,'Team')
        row=next(r for r in fetch(self.connector,grant,True) if r['kind']=='photo')
        return row,self.connector.archive_root/'Samantha-WhatsApp'/row['sha']

    def test_archive_ctime_rehashes_once_but_always_verifies_preview(self):
        from app import personal_connector_archive_files as files
        row,obj=self.archived_picture()
        query=dict(contact_alias='Team',media_type='photo',keywords=['brana'],local_only=True)
        old=self.media(**query)['matches'][0]['media_id']
        db=self.connector.archive_root/'whatsapp-history.sqlite3'
        before=db.read_bytes()
        obj.chmod(0o400)
        current=files.stamp(obj.stat())
        self.assertNotEqual(row['signature'][4],current[4])
        with patch.object(files,'digest',wraps=files.digest) as check:
            self.assertEqual(files.available(row),current)
            self.assertEqual(files.available(row),current)
            self.assertEqual(check.call_count,1)
            with self.assertRaises(ConnectorError):
                self.preview(old)
            hit=self.media(**query)['matches'][0]
            self.assertNotEqual(hit['media_id'],old)
            self.assertEqual(self.preview(hit['media_id'])['source'],'iphone_zip')
            self.assertEqual(check.call_count,2)
            obj.chmod(0o600)
            self.assertEqual(files.available(row),files.stamp(obj.stat()))
            self.assertEqual(check.call_count,3)
        self.assertEqual(db.read_bytes(),before)

    def test_archive_drift_does_not_authorize_replacement_or_modified_bytes(self):
        import os
        from app import personal_connector_archive_files as files
        row,obj=self.archived_picture()
        saved=obj.read_bytes()
        when=obj.stat()
        obj.chmod(0o600)
        self.assertIsNotNone(files.available(row))
        obj.write_bytes(b'X'*len(saved))
        os.utime(obj,ns=(when.st_atime_ns,when.st_mtime_ns))
        self.assertIsNone(files.available(row))
        with self.assertRaises(ConnectorError),files.original(row):
            self.fail('Changed bytes must not reach a decoder')
        replaced=obj.with_name('replacement')
        replaced.write_bytes(saved)
        replaced.chmod(0o600)
        os.utime(replaced,ns=(when.st_atime_ns,when.st_mtime_ns))
        replaced.replace(obj)
        with patch.object(files,'digest') as check:
            self.assertIsNone(files.available(row))
            with self.assertRaises(ConnectorError),files.original(row):
                self.fail('A different inode is not a metadata-only change')
            check.assert_not_called()

    def test_archive_drift_rejects_bad_permissions_links_and_unstable_hash(self):
        import os
        from app import personal_connector_archive_files as files
        row,obj=self.archived_picture()
        obj.chmod(0o644)
        self.assertIsNone(files.available(row))
        obj.chmod(0o600)
        original_digest=files.digest
        def mutate(raw,size):
            value=original_digest(raw,size)
            obj.chmod(0o400)
            return value
        with patch.object(files,'digest',side_effect=mutate):
            self.assertIsNone(files.available(row))
        self.assertIsNotNone(files.available(row))
        for field in range(4):
            different=list(row['signature'])
            different[field]+=1
            self.assertIsNone(files.available(dict(row,signature=different)))
        self.assertIsNone(files.available(dict(row,signature=row['signature'][:4])))
        os.link(obj,obj.with_name('other-link'))
        self.assertIsNone(files.available(row))
        obj.rename(obj.with_name('real'))
        obj.symlink_to(obj.with_name('real'))
        self.assertIsNone(files.available(row))

    def test_archive_hash_is_outside_history_deadline_and_rechecks_revocation(self):
        from contextlib import contextmanager
        from app import personal_connector_archive_files as files,personal_connector_media as media
        _,obj=self.archived_picture()
        obj.chmod(0o400)
        active=[]
        history=media._history
        original_digest=files.digest
        @contextmanager
        def tracked():
            with history() as view:
                active.append(True)
                try:
                    yield view
                finally:
                    active.pop()
        def revoke(raw,size):
            self.assertFalse(active)
            self.toggle(self.gid,False)
            return original_digest(raw,size)
        with patch.object(media,'_history',tracked),patch.object(files,'digest',side_effect=revoke) as check:
            with self.assertRaises(ConnectorError):
                self.media(all_allowed=True,media_type='photo',keywords=['brana'])
            self.assertEqual(check.call_count,1)

    def test_archive_revalidated_photo_can_be_indexed_and_reused(self):
        import struct
        from app import personal_connector_visual as visual
        from app.personal_connector_archive_files import original
        row,obj=self.archived_picture()
        obj.chmod(0o400)
        vector=struct.pack('<768e',1,*([0]*767))
        params=dict(action='archive_analyze',alias='Team',media_type='visual_photo',
                    confirmed=True,limit=20,after='')
        with patch.object(visual,'encode',return_value=[vector]) as model:
            self.assertEqual(self.local(**params)['indexed'],2)
            self.assertEqual(self.local(**params)['cached'],2)
            self.assertEqual(model.call_count,1)
            found=self.media(contact_alias='Team',media_type='photo',semantic_query='brána',
                             from_date='2023-01-01')
            self.assertEqual(found['matches'][0]['source'],'iphone_zip')
        with self.assertRaises(ConnectorError),original(row) as raw:
            self.assertTrue(raw.read(1))
            obj.chmod(0o600)
        with self.assertRaises(ConnectorError):
            self.preview(found['matches'][0]['media_id'])

    def test_archived_file_replacement_unmounted_target_and_undated_items(self):
        self.export_fixture()
        with self.assertRaises(ConnectorError): self.check_export(self.export,external=True)
        plan=self.check_export(self.export)
        with patch('app.personal_connector_archive.target',return_value={'external':True}), self.assertRaises(ConnectorError):
            self.save_archive(plan)
        self.assertFalse((self.connector.private_root/'Samantha-WhatsApp').exists())
        self.save_archive(self.check_export(self.image))
        self.assertEqual(self.save_archive(self.check_export(self.image))['unchanged'],1)
        query=dict(contact_alias='Team',media_type='photo',keywords=['local.jpg'])
        row=self.media(**query)['matches'][0]
        self.assertIsNone(row['sent_at'])
        self.assertIsNone(row['from_me'])
        self.assertEqual(self.media(**query,to_date='2026-01-01')['total_matches'],0)
        obj=next((self.connector.private_root/'Samantha-WhatsApp').iterdir())
        obj.write_bytes(b'j'*obj.stat().st_size)
        with self.assertRaises(ConnectorError):self.preview(row['media_id'])
        self.assertFalse(self.media(**query)['matches'][0]['available_locally'])

    def test_merge_identical_live_and_repeated_message_without_collapsing_distinct_occurrences(self):
        self.export_fixture()
        self.txt.write_text('[01.01.2001 01:16:40] Fixture: Žlutý most a LED\n'*2)
        self.save_archive(self.check_export(self.txt,alias='Fixture'))
        self.assertEqual(self.search(keywords=['zluty'])['total_matches'],2)
        for payload in ({'operator':'NOT'},{'from_time':'9:00'},{'to_time':'24:00'},{'from_time':'12:00','to_time':'02:00'}):
            with self.assertRaises(ConnectorError): self.search(**payload)
        for payload in ({'min_bytes':True},{'max_bytes':-1},{'min_bytes':100,'max_bytes':10},{'operator':[]},{'from_time':'25:03'}):
            with self.assertRaises(ConnectorError): self.media(all_allowed=True,**payload)

    def test_visual_photo_search_without_caption_and_recheck_scope(self):
        import struct
        from app import personal_connector_visual as visual
        self.export_fixture()
        params=dict(action='archive_analyze',alias='Team',media_type='visual_photo',
                    confirmed=True,limit=20,after='')
        query=dict(contact_alias='Team',media_type='photo',semantic_query='oranžová')
        v=struct.pack('<768e',1,*([0]*767))
        with patch.object(visual,'encode',return_value=[v]) as model:
            for changes in ({'confirmed':False},{'limit':True},{'limit':21},{'alias':'other'},
                            {'after':'path'},{'path':'file'},{'speech':True}):
                with self.assertRaises(ConnectorError):
                    self.local(**dict(params,**changes))
            with self.assertRaises(ConnectorError):
                self.actions.execute('archive_analyze',params)
            model.assert_not_called()
            result=self.local(**params)
            self.assertEqual((result['indexed'],result['after']),(1,''))
            self.assertEqual(len(model.call_args.kwargs['images'][0]),224*224*3)
            self.assertEqual(self.local(**params)['cached'],1)
            self.assertEqual(model.call_count,1)
            ordinary=self.media(contact_alias='Team',media_type='photo')
            self.assertEqual(ordinary['analysis_coverage']['with_vector'],1)
            self.assertNotIn('semantic_score',ordinary['matches'][0])
            self.assertEqual(model.call_count,1)
            current=self.media(**query)
            model.assert_called_with(text='oranžová')
            self.assertEqual(current['analysis_coverage'],dict(analyzed=1,with_vector=1,semantic_ranking=True))
            hit=current['matches'][0]
            self.assertEqual(hit['semantic_score'],1.0)
            self.assertIn('podle obrazu',hit['coverage_limit'])
            self.assertNotIn('private metadata',json.dumps(current))
            self.assertNotIn('sha',hit)
            self.assertIn('preview',self.preview(hit['media_id']))
            self.assertEqual(self.media(**query,keywords=['nesmysl'])['total_matches'],0)
            self.assertEqual(self.media(**query,from_date='2023-01-01')['total_matches'],0)
            self.image.write_bytes(b'j'*self.image.stat().st_size)
            self.assertEqual(self.media(**query)['total_matches'],0)
            self.assertEqual(self.local(**params)['skipped'],1)
            self.toggle(self.gid,False)
            with self.assertRaises(ConnectorError): self.media(**query)
            with self.assertRaises(ConnectorError): self.local(**params)

    def test_visual_archive_batch_dedup_rank_paging_and_stale_cursor(self):
        import struct
        from app import personal_connector_visual as visual
        self.export_fixture()
        self.save_archive(self.check_export(self.export))
        params=dict(action='archive_analyze',alias='Team',media_type='visual_photo',
                    confirmed=True,limit=1,after='')
        a=struct.pack('<768e',1,*([0]*767))
        b=struct.pack('<768e',0,1,*([0]*766))
        query=dict(all_allowed=True,media_type='photo',semantic_query='modrá')
        with patch.object(visual,'encode',return_value=[a]) as model:
            first=self.local(**params)
            self.assertEqual(first['indexed'],1)
            self.assertTrue(first['after'])
            second=self.local(**dict(params,after=first['after']))
            self.assertEqual(second['indexed'],1)
            self.assertEqual(model.call_count,1)
            self.assertEqual(self.local(**params)['cached'],2)
            Image.new('RGB',(1400,800),'blue').save(self.image)
            self.db.execute('UPDATE ZWAMEDIAITEM SET ZFILESIZE=? WHERE Z_PK=72',(self.image.stat().st_size,))
            self.db.commit()
            model.return_value=[b]
            self.assertEqual(self.local(**params)['indexed'],1)
            page=self.media(**query,limit=1)
            self.assertEqual(page['total_matches'],2)
            self.assertTrue(page['has_more'])
            self.assertEqual(page['matches'][0]['source'],'whatsapp_mac')
            self.assertEqual(self.media(**query,offset=1)['matches'][0]['source'],'iphone_zip')
            self.toggle(self.gid,False)
            self.toggle(self.gid)
            with self.assertRaises(ConnectorError):
                self.local(**dict(params,after=first['after']))
            self.assertEqual(self.media(contact_alias='Team',media_type='photo')['analysis_coverage']['with_vector'],0)

    def test_visual_revoke_or_swap_during_inference_and_bad_vector(self):
        import struct
        from app import personal_connector_visual as visual
        from app.personal_connector_visual_model import unpack
        self.export_fixture()
        params=dict(action='archive_analyze',alias='Team',media_type='visual_photo',
                    confirmed=True,limit=5,after='')
        for bad in [b'',bytes(1536),struct.pack('<768e',float('nan'),*([0]*767))]:
            self.assertIsNone(unpack(bad))
        def altered(**kwargs):
            self.image.write_bytes(self.image.read_bytes())
            return [struct.pack('<768e',1,*([0]*767))]
        with patch.object(visual,'encode',side_effect=altered):
            self.assertEqual(self.local(**params)['skipped'],1)
        def revoke(**kwargs):
            self.toggle(self.gid,False)
            return [struct.pack('<768e',1,*([0]*767))]
        with patch.object(visual,'encode',side_effect=revoke),self.assertRaises(ConnectorError):
            self.local(**params)
        self.assertFalse((self.connector.private_root/'whatsapp-history.sqlite3').exists())

    def test_visual_czech_prompts_and_missing_model_do_not_bypass_authorization(self):
        import struct
        from app import personal_connector_visual as visual
        from app.personal_connector_visual_model import _prompt
        self.assertIn('swan',_prompt('Labuť na vodě'))
        self.assertIn('dog',_prompt('se psem na horach'))
        self.assertEqual(_prompt('bez psa'), 'bez psa')
        self.assertEqual(_prompt('pestrá louka'), 'pestrá louka')
        self.assertEqual(_prompt('a photograph of a house'),'a photograph of a house')
        self.export_fixture()
        params=dict(action='archive_analyze',alias='Team',media_type='visual_photo',
                    confirmed=True,limit=1,after='')
        value=struct.pack('<768e',1,*([0]*767))
        with patch.object(visual,'encode',return_value=[value]):
            self.local(**params)
        query=dict(contact_alias='Team',media_type='photo',semantic_query='krajina')
        with patch('app.personal_connector_visual_model.subprocess.run') as child:
            for bad in [' ',123,'a\nb']:
                with self.assertRaises(ConnectorError):
                    self.media(**dict(query,semantic_query=bad))
            child.assert_not_called()
        with patch.object(visual,'encode',side_effect=ConnectorError('SEARCH_INDEX_UNAVAILABLE','offline')):
            with self.assertRaises(ConnectorError) as err:
                self.media(**query)
            self.assertEqual(err.exception.code,'SEARCH_INDEX_UNAVAILABLE')
            self.assertEqual(self.media(contact_alias='Team',media_type='photo',keywords=['Archiv'])['total_matches'],1)
        def revoke(**kwargs):
            self.toggle(self.gid,False)
            self.toggle(self.gid)
            return [value]
        with patch.object(visual,'encode',side_effect=revoke),self.assertRaises(ConnectorError):
            self.media(**query)

    def test_visual_and_legacy_ocr_keep_independent_coverage(self):
        import base64,struct
        from app import personal_connector_visual as visual, personal_connector_analysis as analysis
        self.export_fixture()
        self.save_archive(self.check_export(self.export))
        value=struct.pack('<768e',1,*([0]*767))
        encoded=base64.b64encode(struct.pack('<384f',1,*([0]*383))).decode('ascii')
        sample=[dict(seconds=None,description='Krajina',ocr='Město')]
        common=dict(action='archive_analyze',alias='Team',confirmed=True)
        with patch.object(analysis,'_vision',return_value=sample),patch.object(analysis,'vector',return_value=encoded):
            for _ in range(2):
                self.local(**common,media_type='photo',speech=False)
        query=dict(contact_alias='Team',media_type='photo',semantic_query='krajina',keywords=['mesto'])
        with patch.object(visual,'encode',return_value=[value]),patch(
                'app.personal_connector_semantics.vector',return_value=encoded):
            self.local(**common,media_type='visual_photo',limit=1,after='')
            data=self.media(**query)
            self.assertEqual(data['analysis_coverage']['with_vector'],2)
            self.assertEqual(len(data['matches']),2)
            self.assertIn('podle obrazu',data['matches'][0]['coverage_limit'])
            self.assertIn('podle popisu',data['matches'][1]['coverage_limit'])
            with patch.object(visual,'encode',side_effect=ConnectorError('SEARCH_INDEX_UNAVAILABLE','offline')):
                fallback=self.media(**query)
                self.assertEqual(len(fallback['matches']),2)
                self.assertIn('Obrazový model není dostupný',fallback['coverage_limit'])

    def test_analysis_is_local_explicit_scoped_and_bound_to_the_file(self):
        import base64,struct
        from app import personal_connector_analysis as analysis
        self.export_fixture()
        params=dict(action='archive_analyze',alias='Team',media_type='photo',confirmed=True,speech=False)
        query=dict(contact_alias='Team',media_type='photo',keywords=['Prochazka','stitek'],operator='AND')
        values=base64.b64encode(struct.pack('<384f',1,*([0]*383))).decode('ascii')
        sample=[dict(seconds=None,description='Procházka',ocr='Štítek never return raw OCR')]
        with patch.object(analysis,'_vision',return_value=sample) as vision,patch.object(analysis,'vector',return_value=values):
            with self.assertRaises(ConnectorError): self.actions.execute('archive_analyze',params)
            with self.assertRaises(ConnectorError): self.local(**dict(params,confirmed=False))
            with self.assertRaises(ConnectorError): self.local(**dict(params,alias='other'))
            with self.assertRaises(ConnectorError): self.local(**dict(params,path='other'))
            self.assertEqual(self.media(**query)['total_matches'],0)
            vision.assert_not_called()
            self.assertTrue(self.local(**params)['semantic'])
            self.assertEqual(self.local(**params)['indexed'],0)
            self.assertEqual(vision.call_count,1)
        result=self.media(**query)
        self.assertEqual(result['total_matches'],1)
        self.assertNotIn('never return',json.dumps(result))
        self.assertNotIn(values,json.dumps(result))
        self.assertEqual(result['matches'][0]['direct_matches'],dict(description=['Prochazka'],ocr=['stitek']))
        with patch('app.personal_connector_semantics.vector',return_value=values):
            result=self.media(**query,semantic_query='film z dovolené')
            self.assertEqual(result['matches'][0]['semantic_score'],1.0)
            self.assertEqual(result['analysis_coverage']['with_vector'],1)
            self.assertEqual(self.media(contact_alias='Fixture',semantic_query='rodina',media_type='photo')['total_matches'],0)
        with patch('app.personal_connector_semantics.vector',return_value=None):
            with self.assertRaises(ConnectorError): self.media(**query,semantic_query='film')
            with self.assertRaises(ConnectorError): self.media(**query,semantic_query=' ')
        before=self.image.read_bytes()
        self.image.write_bytes(b'j'*len(before))
        self.assertEqual(self.media(**query)['total_matches'],0)
        self.toggle(self.gid,False)
        with self.assertRaises(ConnectorError): self.local(**params)

    def test_revocation_during_analysis_discards_all_results(self):
        self.export_fixture()
        def revoke(*args):
            self.toggle(self.gid,False)
            return dict(scenes=[],vector=None,transcript='')
        with patch('app.personal_connector_analysis._describe',side_effect=revoke),self.assertRaises(ConnectorError):
            self.local(action='archive_analyze',alias='Team',media_type='photo',confirmed=True,speech=False)
        self.assertFalse((self.connector.private_root/'whatsapp-history.sqlite3').exists())

    def test_video_keeps_representative_scene_changes_and_local_speech_is_optional(self):
        from app import personal_connector_analysis as analysis
        self.export_fixture()
        black=Image.new('RGB',(320,180),'black')
        red=Image.new('RGB',(320,180),'red')
        with patch.object(analysis,'_ffmpeg',return_value='mock'),patch.object(
                analysis,'_frame',side_effect=[black,black,red,red]):
            frames=analysis._frames(None,2)
            self.assertEqual([x[0] for x in frames],[.25,1.25])
        with self.assertRaises(ConnectorError) as err:
            self.local(action='archive_analyze',alias='Team',media_type='audio',confirmed=True,speech=True)
        self.assertEqual(err.exception.code,'SEARCH_INDEX_UNAVAILABLE')

    def test_standalone_enrichment_repeat_and_unassigned_sender(self):
        self.export_fixture()
        self.txt.write_text('[10. 4. 2023 08:04:00] Zdeněk: Text bez známého směru\n'
                            '[10. 4. 2023 08:05:00] Eva: <attached: local.jpg> Fotografie\n')
        self.save_archive(self.check_export(self.txt,alias='Fixture'))
        row=self.search(keywords=['text'],author='Zdenek')['matches'][0]
        self.assertEqual(row['sender'],'Zdeněk')
        self.assertIsNone(row['from_me'])
        self.assertEqual(self.save_archive(self.check_export(self.image,alias='Fixture'))['updated'],1)
        self.assertEqual(self.save_archive(self.check_export(self.image,alias='Fixture'))['unchanged'],1)
        result=self.media(contact_alias='Fixture',media_type='photo')
        self.assertEqual(result['total_matches'],1)
        self.assertTrue(result['matches'][0]['available_locally'])
        self.assertIsNotNone(result['matches'][0]['sent_at'])
        self.assertEqual(self.save_archive(self.check_export(self.txt,alias='Fixture',me='Zdeněk'))['updated'],2)
        self.assertEqual(self.search(keywords=['text'],author='já')['total_matches'],1)
        self.assertTrue(self.media(contact_alias='Fixture',media_type='photo')['matches'][0]['available_locally'])

    def test_attachment_merge_matches_one_to_one_only_with_evidence(self):
        from app.personal_connector_media import _merge_overlaps
        meta=dict(chat_alias='Team',sender='Test',sent_at='2024-01-01T04:05:00+01:00',
                  media_type='photo',size_bytes=128,available_locally=True,file_name=None,caption=None)
        a=((1,),dict(meta,source='whatsapp_mac'),'same')
        b=((2,),dict(meta,source='iphone_zip'),'same')
        self.assertEqual(len(_merge_overlaps([a,b,b])),2)
        self.assertEqual(len(_merge_overlaps([a,(*b[:2],'different')])),2)
        self.assertEqual(len(_merge_overlaps([(*a[:2],None),(*b[:2],None)])),2)
        self.assertEqual(len(_merge_overlaps([a,(b[0],dict(b[1],sender='Else'),b[2])])),2)
        later=(b[0],dict(b[1],sent_at='2024-01-01T04:05:02+01:00'),b[2])
        self.assertEqual(_merge_overlaps([later,a])[0][1]['sources'],['whatsapp_mac','iphone_zip'])
        self.assertEqual(len(_merge_overlaps([a,later])),1)
        self.assertEqual(len(_merge_overlaps([a,later,later])),3)
        self.assertEqual(len(_merge_overlaps([a,(*later[:2],'different')])),2)
        weak=[(rank,dict(info,caption='Test',file_name='test.jpg'),None) for rank,info,_ in (a,later)]
        self.assertEqual(len(_merge_overlaps(weak)),2)

    def test_clock_skew_needs_a_unique_pair_and_the_same_sender_and_text(self):
        from app.personal_connector_unified import text_stream
        def combine(local,imported,sender='Eva',body='Důkaz',mine=False):
            live=[(t,False,'\u200eDůkaz',1) for t in local]
            rows=[dict(stamp=t,sender=sender,body=body,mine=mine,source='iphone_txt') for t in imported]
            return [item[0] for item in text_stream(live,rows,'Team',{1:'Eva'})]
        self.assertEqual(combine([10],[13]),[10])
        self.assertEqual(combine([10],[8]),[10])
        self.assertEqual(combine([10],[14]),[14,10])
        self.assertEqual(combine([10],[11],sender='Petr'),[11,10])
        self.assertEqual(combine([10],[11],sender=''),[11,10])
        self.assertEqual(combine([10],[11],body='Dukaz'),[11,10])
        self.assertEqual(combine([10],[11],mine=True),[11,10])
        self.assertEqual(combine([10],[12,11]),[12,11,10])
        self.assertEqual(combine([12,10],[11]),[12,11,10])
        self.assertEqual(combine([12,10],[12,11]),[12,10])
        self.assertEqual(combine([10],[11,10]),[11,10])
        self.assertEqual(combine([20,10],[21,15,9]),[20,15,10])

    def test_named_missing_file_enriches_omission_without_losing_caption(self):
        self.export_fixture()
        header='[10. 4. 2023 08:05:00] Eva: '
        self.txt.write_text(header+'Na louce \u200eobrázek vynechán\n')
        self.save_archive(self.check_export(self.txt))
        self.txt.write_text(header+'<attached: snímek.jpg>\n')
        self.assertEqual(self.save_archive(self.check_export(self.txt))['updated'],1)
        self.assertEqual(self.save_archive(self.check_export(self.txt))['unchanged'],1)
        self.content=self.txt.read_text()
        self.write_zip()
        self.assertEqual(self.save_archive(self.check_export(self.export))['updated'],1)
        self.txt.write_text(header+'Na louce \u200eobrázek vynechán\n')
        self.assertEqual(self.save_archive(self.check_export(self.txt))['unchanged'],1)
        rows=self.media(contact_alias='Team',media_type='photo',keywords=['louce'])['matches']
        self.assertEqual(len(rows),1)
        self.assertTrue(rows[0]['available_locally'])
        self.assertEqual(rows[0]['file_name'],'snímek.jpg')
        self.txt.write_text(header+'U rybníka \u200eobrázek vynechán\n')
        self.assertEqual(self.save_archive(self.check_export(self.txt))['added'],1)

    def test_omitted_placeholder_then_full_zip_has_no_duplicate(self):
        self.export_fixture()
        self.txt.write_text('[10. 4. 2023 08:05:00] Eva: image omitted\n')
        self.save_archive(self.check_export(self.txt))
        self.assertEqual(self.save_archive(self.check_export(self.export))['updated'],1)
        self.assertEqual(self.save_archive(self.check_export(self.txt))['unchanged'],1)
        rows=self.media(contact_alias='Team',media_type='photo',from_date='2023-01-01')['matches']
        self.assertEqual(len(rows),1)
        self.assertTrue(rows[0]['available_locally'])
