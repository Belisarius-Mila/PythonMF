"""Synthetic local WhatsApp store. No launcher, real contact or network."""
import hashlib
import json
from pathlib import Path
import sqlite3
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
from uuid import uuid4

from app.personal_connector import PersonalConnector
from app import personal_connector_policy as policy
from app import personal_connector_receipts as receipts
from app.personal_connector_search import APPLE_EPOCH, STORE, control_search
from app.personal_connector_send import NativeWhatsAppTransport, PersonalWhatsAppSender
from app.personal_connector_whatsapp import PersonalWhatsApp
from app.personal_connector_worker import ConnectorWorker


class OutboundReceiptTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        home = Path(temp.name).resolve()
        self.enterContext(patch('pathlib.Path.home', return_value=home))
        self.now = APPLE_EPOCH + 1000
        self.end = self.now + 20
        self.phone = '+12025550129'
        self.text = 'Přesná zpráva.\n\nČas? 💬'
        self.root = home / STORE
        self.root.parent.mkdir(parents=True)
        self.db = sqlite3.connect(self.root, isolation_level=None)
        self.addCleanup(self.db.close)
        self.db.executescript("""
            CREATE TABLE Z_METADATA(Z_UUID);
            INSERT INTO Z_METADATA VALUES ('one');
            CREATE TABLE ZWACHATSESSION(Z_PK,ZCONTACTJID,ZSESSIONTYPE,ZREMOVED,ZHIDDEN,ZGROUPINFO);
            INSERT INTO ZWACHATSESSION VALUES (1,'12025550129@s.whatsapp.net',0,0,0,NULL);
            CREATE TABLE ZWAMESSAGE(Z_PK INTEGER PRIMARY KEY,ZSTANZAID,ZMESSAGEDATE,ZSENTDATE,
              ZMESSAGEERRORSTATUS,ZMESSAGESTATUS,ZGROUPMEMBER,ZMESSAGETYPE,ZTEXT,ZMEDIAITEM,
              ZCHATSESSION,ZISFROMME);
            CREATE TABLE ZWAMEDIAITEM(Z_PK,ZMESSAGE,ZTITLE,ZMEDIALOCALPATH,ZFILESIZE);
        """)
        self.add(1)  # Existing exact same message must never be reused.
        self.cfg = {'enabled':True, 'wa_search':{'contact':{
            'revision':'r1','nonce':'g1','chat':1,'store':'one','media_nonce':'m1'}}}
        self.body = {'recipient':{'contact_id':'contact','phone':self.phone,'revision':'r1'},
                     'text':self.text, 'attachments':[]}
        self.pin = receipts.capture(self.cfg, self.body, receipts.CLIENT)
        self.assertEqual(self.pin['last'], 1)

    def add(self, key, *, kind=0, text=None):
        self.db.execute('INSERT INTO ZWAMESSAGE VALUES (?,?,?,?,0,6,NULL,?,?,?,1,1)',
                        (key, 'stanza'+str(key), 1011.342, 1011.518, kind,
                         self.text if text is None else text, key if kind else None))

    def verify(self):
        return receipts.verify(self.cfg,self.body,self.pin,self.now,self.end,self.end+1)

    def test_exact_batch_only(self):
        self.assertFalse(self.verify())
        self.add(2)
        self.assertTrue(self.verify())
        for column, value in [('ZTEXT',self.text+' '),('ZTEXT',self.text.replace('\n',' ')),
                              ('ZTEXT',self.text.replace('ř','r\u030c')),('ZMESSAGESTATUS',1),
                              ('ZMESSAGEERRORSTATUS',1),('ZSTANZAID',''),('ZMESSAGETYPE',8),
                              ('ZISFROMME',0),('ZCHATSESSION',2),('ZGROUPMEMBER',18),
                              ('ZSENTDATE',None),('ZSENTDATE',0),('ZSENTDATE',1029),
                              ('ZMESSAGEDATE',999),('ZMESSAGEDATE',1021)]:
            with self.subTest(column=column,value=value):
                self.db.execute(f'UPDATE ZWAMESSAGE SET {column}=? WHERE Z_PK=2',(value,))
                self.assertFalse(self.verify())
                self.db.execute('DELETE FROM ZWAMESSAGE WHERE Z_PK=2')
                self.add(2)
        self.add(3)
        self.assertFalse(self.verify())

    def test_requires_matching_store_grant_build_and_lifetime(self):
        self.add(2)
        self.assertIsNone(receipts.capture(self.cfg,self.body,'unknown'))
        self.assertFalse(receipts.verify(self.cfg,self.body,self.pin,self.now,self.end,self.end+121))
        self.cfg['wa_search']['contact']['nonce']='renewed'
        self.assertFalse(self.verify())
        self.cfg['wa_search']['contact']['nonce']='g1'
        self.db.execute("UPDATE Z_METADATA SET Z_UUID='two'")
        self.assertFalse(self.verify())
        self.assertIsNone(receipts.capture(self.cfg,self.body,receipts.CLIENT))
        self.cfg['wa_search'].clear()
        with patch.object(receipts,'_history',side_effect=AssertionError('unauthorized access')):
            self.assertIsNone(receipts.capture(self.cfg,self.body,receipts.CLIENT))
            self.assertFalse(self.verify())

    def attachment(self, key, name, kind, caption=None, as_document=True):
        content = (name+'-fixture').encode()
        rel = 'Media/12025550129@s.whatsapp.net/aa/bb/'+name
        file = self.root.parent/'Message'/rel
        file.parent.mkdir(parents=True,exist_ok=True)
        file.write_bytes(content)
        self.add(key, kind=8 if as_document else {'photo':1,'video':2}[kind],
                 text=name if as_document else '')
        self.db.execute('INSERT INTO ZWAMEDIAITEM VALUES (?,?,?,?,?)',
                        (key,key,caption,rel,len(content)))
        self.body['attachments'].append({'kind':kind,'name':name,'size_bytes':len(content),
                                        'sha256':hashlib.sha256(content).hexdigest()})
        return file

    def test_mac_document_stem_requires_exact_full_name_caption_and_bytes(self):
        name = 'ChatGPT-a.b-žluťoučký.png'
        file = self.attachment(2, name, 'photo', self.text)
        self.db.execute('UPDATE ZWAMESSAGE SET ZTEXT=? WHERE Z_PK=2', (Path(name).stem,))
        self.assertFalse(self.verify())
        self.db.execute('ALTER TABLE ZWAMEDIAITEM ADD COLUMN ZAUTHORNAME')
        for value in (None, '', Path(name).stem, Path(name).stem+'.jpg', 'other.png'):
            self.db.execute('UPDATE ZWAMEDIAITEM SET ZAUTHORNAME=?', (value,))
            self.assertFalse(self.verify())
        self.db.execute('UPDATE ZWAMEDIAITEM SET ZAUTHORNAME=?', (name,))
        self.assertTrue(self.verify())
        self.db.execute("UPDATE ZWAMESSAGE SET ZTEXT='other' WHERE Z_PK=2")
        self.assertFalse(self.verify())
        self.db.execute('UPDATE ZWAMESSAGE SET ZTEXT=? WHERE Z_PK=2', (Path(name).stem,))
        self.db.execute('UPDATE ZWAMEDIAITEM SET ZTITLE=NULL')
        self.assertFalse(self.verify())
        self.body['text'] = ''
        self.assertTrue(self.verify())
        file.write_bytes(b'X' * file.stat().st_size)
        self.assertFalse(self.verify())

    def test_photo_video_document_whole_batch_or_nothing(self):
        photo=self.attachment(2,'image.jpg','photo',self.text)
        self.assertTrue(self.verify())
        self.attachment(3,'clip.mp4','video')
        self.assertTrue(self.verify())
        self.attachment(4,'document.pdf','document')
        self.assertTrue(self.verify())
        self.db.execute("UPDATE ZWAMESSAGE SET ZSTANZAID='stanza2' WHERE Z_PK=3")
        self.assertFalse(self.verify())
        self.db.execute("UPDATE ZWAMESSAGE SET ZSTANZAID='stanza3' WHERE Z_PK=3")
        self.db.execute("UPDATE ZWAMEDIAITEM SET ZTITLE='wrong' WHERE Z_PK=2")
        self.assertFalse(self.verify())
        self.db.execute("UPDATE ZWAMEDIAITEM SET ZTITLE=? WHERE Z_PK=2",(self.text,))
        photo.write_bytes(b'X'*photo.stat().st_size)
        self.assertFalse(self.verify())
        self.db.execute('DELETE FROM ZWAMESSAGE WHERE Z_PK=4')
        self.assertFalse(self.verify())

    def test_native_media_needs_access_and_unchanged_bytes(self):
        self.body['text']=''
        self.attachment(2,'image.jpg','photo',as_document=False)
        self.attachment(3,'clip.mp4','video',as_document=False)
        self.assertTrue(self.verify())
        self.cfg['wa_search']['contact'].pop('media_nonce')
        self.assertIsNone(receipts.capture(self.cfg,self.body,receipts.CLIENT))
        self.assertFalse(self.verify())

    def worker(self, *, late=False, reply=None, media=False, changed=False, mac_name=False):
        home=Path.home()
        (home/'photos').mkdir()
        self.pc=PersonalConnector(home/'private',clock=lambda:self.now)
        self.pc.control(dict(action='configure',root=str(home/'photos'),confirmed=True))
        self.pc.control(dict(action='enable',confirmed=True))
        self.wa=PersonalWhatsApp(self.pc)
        self.cid=self.wa.pair_contact(dict(request_id=str(uuid4()),confirmed=True,alias='Fixture',
                                            display_name='Test',phone=self.phone))['contact_id']
        policy.control(self.wa,dict(action='wa_master',enabled=True,confirmed=True,request_id=str(uuid4())))
        policy.control(self.wa,dict(action='wa_permission',recipient_id=self.cid,mode='auto',
                                     allow=['text','document'],confirmed=True,request_id=str(uuid4())))
        control_search(self.pc,dict(action='enable_search',contact_id=self.cid,confirmed=True))
        self.rid=str(uuid4())
        self.job=dict(id=str(uuid4()),kind='send_whatsapp',lease=str(uuid4()),expires_at=self.now+300,
                      args=dict(request_id=self.rid,text=self.text,contact_alias='Fixture',intent='send_now'))
        if media:
            control_search(self.pc,dict(action='enable_media_search',grant_id=self.cid,confirmed=True))
            policy.control(self.wa,dict(action='wa_directory',directory='documents',allow=['document'],
                                        confirmed=True,request_id=str(uuid4())))
            (home/'photos'/'test.txt').write_bytes(b'test.txt-fixture')
            fid=self.pc.list_files('documents','document',1)['files'][0]['file_id']
            self.job['args']['file_ids'] = [fid]
        self.relay=Mock()
        self.relay.call.side_effect=lambda method,_:{'job':self.job} if method=='claim' else {}
        self.enterContext(patch.object(NativeWhatsAppTransport,'_checked_target',
                                       return_value=(home/'fixture-sender',receipts.CLIENT)))
        def fake_process(*args,**kwargs):
            self.now=self.end
            if media:
                file=self.attachment(2,'test.txt','document',self.text)
                if mac_name:
                    self.db.execute('ALTER TABLE ZWAMEDIAITEM ADD COLUMN ZAUTHORNAME')
                    self.db.execute('UPDATE ZWAMEDIAITEM SET ZAUTHORNAME=?', (file.name,))
                    self.db.execute('UPDATE ZWAMESSAGE SET ZTEXT=? WHERE Z_PK=2', (file.stem,))
                if changed:
                    file.write_bytes(b'X'*file.stat().st_size)
            elif not late:
                self.add(2)
            result=reply or dict(state='unknown',error='UNKNOWN_SEND_STATE',retry_allowed=False)
            return SimpleNamespace(returncode=0,stdout=json.dumps(result))
        self.send=self.enterContext(patch('app.personal_connector_send.subprocess.run',side_effect=fake_process))
        return ConnectorWorker(self.relay,self.pc).once()

    def status(self):
        return PersonalWhatsAppSender(self.wa).status(self.rid)

    def test_unknown_resolved_without_delivery_claim_or_resend(self):
        self.assertEqual(self.worker()['state'],'sent')
        self.assertTrue(self.status()['send_verified'])
        self.assertFalse(self.status()['delivery_verified'])
        self.assertEqual(self.status()['delivery_status'],'unknown')
        self.assertFalse(self.status()['retry_allowed'])
        self.assertNotIn(self.text,json.dumps(self.status()))
        self.job['lease']=str(uuid4())
        self.assertEqual(ConnectorWorker(self.relay,self.pc).once()['state'],'sent')
        self.send.assert_called_once()

    def test_late_evidence_restart_relays_only_status_and_never_resends(self):
        self.assertEqual(self.worker(late=True)['state'],'unknown')
        self.assertTrue(self.status()['verification_pending'])
        self.assertTrue(self.wa.operation_status(self.rid)['verification_pending'])
        worker=ConnectorWorker(self.relay,self.pc)
        worker._heartbeat()
        self.assertEqual(self.status()['state'],'unknown')
        self.now+=32
        self.add(2)
        worker._heartbeat()
        self.assertEqual(self.status()['state'],'sent')
        self.assertEqual(self.wa.operation_status(self.rid)['delivery_state'],'sent')
        self.assertFalse(self.status()['verification_pending'])
        worker._heartbeat()
        calls=[c.args[1] for c in self.relay.call.call_args_list if c.args[0]=='send-status']
        self.assertEqual(len(calls),1)
        self.assertEqual(calls[0]['job_id'],self.job['id'])
        self.assertFalse(calls[0]['result']['retry_allowed'])
        self.assertNotIn('pending_proof',json.dumps(calls))
        self.send.assert_called_once()

    def test_revoked_permission_blocks_late_proof(self):
        self.assertEqual(self.worker(late=True)['state'],'unknown')
        control_search(self.pc,dict(action='disable_search',contact_id=self.cid,confirmed=True))
        self.add(2)
        ConnectorWorker(self.relay,self.pc)._heartbeat()
        self.assertEqual(self.status()['state'],'unknown')
        self.send.assert_called_once()

    def test_untrusted_or_incomplete_reply_is_not_an_attempt(self):
        self.assertEqual(self.worker(reply={'state':'unknown'})['state'],'unknown')
        self.assertFalse(self.status()['send_verified'])
        self.send.assert_called_once()

    def test_native_read_status_is_preserved(self):
        self.assertEqual(self.worker(reply={'state':'sent','verified':True,'delivery_status':'read'})['state'],'sent')
        self.assertEqual(self.status()['delivery_status'],'read')
        self.assertTrue(self.status()['delivery_verified'])
        self.assertTrue(self.status()['read_verified'])
        self.assertTrue(self.wa.operation_status(self.rid)['read_verified'])
        self.send.assert_called_once()

    def test_mac_document_after_unknown_proves_sent_only_and_cannot_replay(self):
        self.assertEqual(self.worker(media=True, mac_name=True)['state'], 'sent')
        self.assertTrue(self.status()['send_verified'])
        self.assertFalse(self.status()['delivery_verified'])
        self.assertFalse(self.status()['read_verified'])
        self.assertFalse(self.status()['retry_allowed'])
        self.job['lease'] = str(uuid4())
        self.assertEqual(ConnectorWorker(self.relay,self.pc).once()['state'], 'sent')
        self.send.assert_called_once()

    def test_attachment_gui_plus_file_preserves_delivered(self):
        outcome=self.worker(media=True,reply={'state':'sent','verified':True,'delivery_status':'delivered'})
        self.assertEqual(outcome['state'],'sent')
        self.assertTrue(self.status()['delivery_verified'])
        self.assertFalse(self.status()['read_verified'])
        self.assertFalse(self.wa.operation_status(self.rid)['read_verified'])
        self.send.assert_called_once()

    def test_attachment_ui_filename_never_certifies_another_file(self):
        claim={'state':'sent','verified':True,'delivery_status':'read'}
        self.assertEqual(self.worker(media=True,changed=True,reply=claim)['state'],'unknown')
        self.assertFalse(self.status()['delivery_verified'])
        self.assertFalse(self.status()['read_verified'])
        self.send.assert_called_once()

    def test_late_timeout_is_final_no_second_transport(self):
        self.assertEqual(self.worker(late=True)['state'],'unknown')
        self.now+=121
        self.add(2)
        worker=ConnectorWorker(self.relay,self.pc)
        worker._heartbeat()
        worker._heartbeat()
        self.assertEqual(self.status()['state'],'unknown')
        self.assertFalse(self.status()['retry_allowed'])
        self.assertFalse(self.status()['verification_pending'])
        self.assertEqual(sum(c.args[0]=='send-status' for c in self.relay.call.call_args_list),1)
        self.send.assert_called_once()

    def test_pre_action_failure_never_uses_history(self):
        self.assertEqual(self.worker(reply={'state':'failed','send_attempted':False})['state'],'failed')
        self.assertFalse(self.status()['send_verified'])
        self.send.assert_called_once()
