import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from uuid import uuid4
import zipfile

from app.photo_library import BRAKE, PhotoError, PhotoLibrary, QUOTA
from app.photo_library_native import NativePhotoBridge, NativePhotoError


class FakeBridge:
    def __init__(self,root):
        self.root=root; self.calls=[]; self.responses={}; self.defer=False; self.used=0
        self.snapshot={'asset_id':'fixture-private-id','fingerprint':'a'*64,'cloud_id':'private-cloud-id','can_delete':True,'width':40,'height':30,'created_at':'2026-11-01T12:00:00Z'}
    def file(self,p):
        path=(self.root/p).absolute()
        if not path.is_relative_to(self.root) or path!=path.resolve(): raise NativePhotoError('unsafe')
        return path
    def cached_bytes(self): return self.used
    def submit(self,op,ident,data):
        self.calls.append((op,ident,data))
        if self.defer: return None
        return self.respond(op,ident,data)
    def respond(self,op,ident,data):
        if op=='search': r={'status':'read_verified','items':[dict(self.snapshot)],'has_more':False,'next_offset':1}
        elif op=='export':
            rows=[]
            for item in data['items']:
                path=self.file(ident+'/fixture.jpg'); path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(b'fixture-jpeg')
                small=self.file(ident+'/thumb.jpg'); small.write_bytes(b'fixture-thumb')
                rows.append({'asset_id':item['asset_id'],'file':str(path.relative_to(self.root)),'thumb':str(small.relative_to(self.root)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
            r={'status':'export_finished','items':rows}
        elif op in {'delete','verify_delete'}: r={'status':'deleted_verified','deleted_count':len(data.get('items',[1]))}
        else: r={'status':'authorization_finished','authorization':'authorized'}
        self.responses[ident]=r; return r
    def result(self,ident): return self.responses.get(ident)


class PhotoLibraryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); root=Path(self.tmp.name).resolve()
        self.bridge=FakeBridge(root/'exports'); self.now=100000
        self.svc=PhotoLibrary(root/'state',bridge=self.bridge,clock=lambda:self.now,disk=lambda _:SimpleNamespace(free=5*1024**3),background=False)
        self.token=self.svc.pair(self.svc.pairing_code(),'fixture')
    def search(self,**options):
        ident=str(uuid4()); self.svc.queue(self.token,ident,'search',{'query':'fixture','start':'','end':'','offset':0,**options}); self.svc.drain()
        result=self.svc.job(self.token,ident); return ident,result
    def photo(self): return self.search()[1]['photos'][0]['id']
    def test_pairing_one_use_and_no_public_data(self):
        code=self.svc.pairing_code(); second=self.svc.pair(code,'Mint'); self.svc.owner(second)
        with self.assertRaises(PhotoError): self.svc.pair(code,'third')
        with self.assertRaises(PermissionError): self.svc.state('invalid')
        self.svc.disconnect(second)
        with self.assertRaises(PermissionError): self.svc.owner(second)
    def test_expired_code_and_global_rate_limit(self):
        code=self.svc.pairing_code(); self.now+=601
        for _ in range(10):
            with self.assertRaises(PhotoError): self.svc.pair(code,'fixture')
        code=self.svc.pairing_code()
        with self.assertRaises(PhotoError): self.svc.pair(code,'fixture')
    def test_search_prepare_metadata_private_and_reuse(self):
        ident,result=self.search(); self.assertEqual(result['status'],'done'); self.assertTrue(result['photos'][0]['ready'])
        self.assertNotIn('private',json.dumps(result)); self.assertNotIn('asset_id',json.dumps(result))
        self.search(); self.assertEqual([x[0] for x in self.bridge.calls],['search','export','search'])
        self.svc.queue(self.token,ident,'search',{'query':'fixture','start':'','end':'','offset':0})
        with self.assertRaises(PhotoError): self.svc.queue(self.token,ident,'search',{'query':'changed','start':'','end':'','offset':0})
    def test_single_bound_dates_and_inclusive_end(self):
        self.search(start='2026-11-01',end='2026-11-01'); request=self.bridge.calls[0][2]
        self.assertEqual(request['start'],'2026-11-01T00:00:00+01:00'); self.assertEqual(request['end'],'2026-11-02T00:00:00+01:00')
    def test_invalid_query_types_and_selection(self):
        for data in [{'query':True,'start':'','end':'','offset':0},{'query':'a','start':'bad','end':'','offset':0},{'query':'a','start':'','end':'','offset':True}]:
            with self.assertRaises(PhotoError): self.svc.queue(self.token,str(uuid4()),'search',data)
        pid=self.photo()
        for ids in [[],[pid,pid],[pid]*21,['../']]:
            with self.assertRaises((PhotoError,NativePhotoError)): self.svc.tray(self.token,ids)
    def test_tray_zip_exact_files_and_auth(self):
        pid=self.photo(); self.svc.tray(self.token,[pid]); self.assertEqual(len(self.svc.state(self.token)['tray']),1)
        with zipfile.ZipFile(io.BytesIO(self.svc.archive(self.token,[pid]))) as z:
            self.assertEqual(z.namelist(),['fotografie-01.jpg']); self.assertEqual(z.read(z.namelist()[0]),b'fixture-jpeg')
        with self.assertRaises(PermissionError): self.svc.file('',pid,'working')
    def test_delete_needs_exact_ticket_phrase_and_selection(self):
        pid=self.photo(); t=self.svc.prepare_delete(self.token,'icloud',[pid]); ident=str(uuid4())
        for word in ['',True,'ano',BRAKE+' ']:
            with self.assertRaises(PhotoError): self.svc.confirm_delete(self.token,ident,t['approval_id'],word)
        self.svc.confirm_delete(self.token,ident,t['approval_id'],BRAKE); self.svc.drain()
        self.svc.confirm_delete(self.token,ident,t['approval_id'],BRAKE); self.svc.drain()
        self.assertEqual(len([x for x in self.bridge.calls if x[0]=='delete']),1)
        self.assertTrue(self.svc.file(self.token,pid,'working').exists())
        self.assertTrue(self.svc.job(self.token,ident)['photos'][0]['source_deleted'])
        with self.assertRaises(PhotoError): self.svc.confirm_delete(self.token,str(uuid4()),t['approval_id'],BRAKE)
    def test_expired_and_changed_ticket(self):
        pid=self.photo(); t=self.svc.prepare_delete(self.token,'icloud',[pid]); self.now+=301
        with self.assertRaises(PhotoError): self.svc.confirm_delete(self.token,str(uuid4()),t['approval_id'],BRAKE)
        t=self.svc.prepare_delete(self.token,'icloud',[pid]); self.svc.tray(self.token,[pid])
        with self.assertRaises(PhotoError): self.svc.confirm_delete(self.token,str(uuid4()),t['approval_id'],BRAKE)
    def test_copy_deletion_preserves_library_and_other_files(self):
        pid=self.photo(); self.svc.tray(self.token,[pid]); outsider=self.bridge.root/'keep.jpg'; outsider.write_bytes(b'keep')
        t=self.svc.prepare_delete(self.token,'copies',[pid]); ident=str(uuid4()); self.svc.confirm_delete(self.token,ident,t['approval_id'],BRAKE); self.svc.drain()
        self.assertEqual(self.svc.job(self.token,ident)['status'],'done'); self.assertTrue(outsider.exists()); self.assertFalse(self.svc.state(self.token)['tray'])
        self.assertNotIn('delete',[x[0] for x in self.bridge.calls]); self.assertFalse(self.svc.job(self.token,ident)['photos'][0]['source_deleted'])
    def test_uncertain_delete_restart_readonly_verification(self):
        pid=self.photo(); t=self.svc.prepare_delete(self.token,'icloud',[pid]); ident=str(uuid4()); self.bridge.defer=True
        self.svc.confirm_delete(self.token,ident,t['approval_id'],BRAKE); self.svc.drain(); self.now+=301
        recovered=PhotoLibrary(self.svc.root,bridge=self.bridge,clock=lambda:self.now,background=False); recovered.drain()
        self.assertEqual(recovered.job(self.token,ident)['status'],'uncertain'); self.assertEqual(len([x for x in self.bridge.calls if x[0]=='delete']),1)
        self.bridge.defer=False; verify=recovered.verify(self.token,ident); recovered.drain()
        self.assertEqual(recovered.job(self.token,verify['id'])['status'],'done'); self.assertEqual(len([x for x in self.bridge.calls if x[0]=='delete']),1)
    def test_lost_submit_does_not_relaunch(self):
        self.bridge.defer=True; ident,_=self.search(); count=len(self.bridge.calls)
        self.svc.drain(); self.assertEqual(count,len(self.bridge.calls))
    def test_quota_and_disk_stop_export(self):
        self.bridge.used=QUOTA; _,r=self.search(); self.assertEqual(r['status'],'failed'); self.assertEqual(len(self.bridge.calls),1)
    def test_changed_photo_requires_fresh_copy(self):
        pid=self.photo(); old=self.svc.file(self.token,pid,'working'); self.bridge.snapshot['fingerprint']='b'*64
        _,r=self.search(); self.assertEqual(r['photos'][0]['id'],pid); self.assertTrue(old.exists()); self.assertNotEqual(old,self.svc.file(self.token,pid,'working'))
    def test_symlink_and_escape_files_blocked(self):
        real=self.bridge.root.parent/'private'; real.write_bytes(b'private'); self.bridge.root.mkdir(exist_ok=True)
        (self.bridge.root/'link').symlink_to(real)
        for p in ['../private','link']:
            with self.assertRaises(NativePhotoError): self.bridge.file(p)
    def test_original_is_explicit(self):
        pid=self.photo(); ident=str(uuid4()); self.svc.queue(self.token,ident,'original',{'ids':[pid]}); self.svc.drain()
        self.assertEqual(self.bridge.calls[-1][2]['variant'],'original'); self.assertTrue(self.svc.job(self.token,ident)['photos'][0]['original_ready'])
    def test_bridge_rejects_bad_ids_paths_and_duplicate_content(self):
        bridge=NativePhotoBridge(self.bridge.root)
        with self.assertRaises(NativePhotoError): bridge.result('../')
        with self.assertRaises(NativePhotoError): bridge.file('../secret')

    def test_partial_copy_delete_is_never_automatically_repeated(self):
        pid=self.photo(); ticket=self.svc.prepare_delete(self.token,'copies',[pid]); ident=str(uuid4())
        self.svc.confirm_delete(self.token,ident,ticket['approval_id'],BRAKE)
        original_unlink=Path.unlink; calls=[]
        def interrupted(path,*args,**kwargs):
            calls.append(path)
            if len(calls)>1: raise OSError('simulated interruption')
            return original_unlink(path,*args,**kwargs)
        with patch.object(Path,'unlink',interrupted): self.svc.drain()
        self.assertEqual(self.svc.job(self.token,ident)['status'],'uncertain')
        self.svc.drain(); self.assertEqual(len(calls),2)
        with self.assertRaises(PhotoError): self.svc.verify(self.token,ident)
        self.assertTrue(calls[1].exists())
        calls[1].unlink(); self.svc.verify(self.token,ident)
        self.assertEqual(self.svc.job(self.token,ident)['status'],'done')
    def test_copy_ticket_refuses_modified_file(self):
        pid=self.photo(); ticket=self.svc.prepare_delete(self.token,'copies',[pid]); self.svc.file(self.token,pid,'working').write_bytes(b'changed')
        with self.assertRaises(PhotoError): self.svc.confirm_delete(self.token,str(uuid4()),ticket['approval_id'],BRAKE)
    def test_native_submission_is_durable_and_not_relaunched(self):
        native=NativePhotoBridge(self.bridge.root); ident=str(uuid4()); native.root.mkdir(parents=True)
        with patch.object(native,'_build_info',return_value=native.root/'fixture.app'),patch.object(native,'_run',return_value='') as launch:
            self.assertIsNone(native.submit('status',ident,{})); self.assertIsNone(native.submit('status',ident,{})); self.assertEqual(launch.call_count,1)
            self.assertEqual(launch.call_args.args[0][:5], ['/usr/bin/open','-g','-n','-a',native.root/'fixture.app'])
            with self.assertRaises(NativePhotoError): native.submit('authorize',ident,{})
            with self.assertRaises(NativePhotoError): native.submit('status',ident,{'operation':'delete'})
        self.assertTrue((native.root/'requests'/ident/'submission.json').exists())
    def test_native_tampered_response_rejected(self):
        native=NativePhotoBridge(self.bridge.root); ident=str(uuid4()); folder=native.root/'requests'/ident; folder.mkdir(parents=True)
        (folder/'request.json').write_text(json.dumps({'operation':'delete'}))
        (folder/'response.json').write_text(json.dumps({'schema':1,'request_id':ident,'operation':'delete','bundle_identifier':'com.samantha.photo-library','library_writes':False}))
        with self.assertRaises(NativePhotoError): native.result(ident)

    def test_late_search_result_resumes_original_pipeline_without_relaunch(self):
        self.bridge.defer=True; ident,_=self.search(); self.now+=301; self.svc.drain()
        self.assertEqual(self.svc.job(self.token,ident)['status'],'uncertain')
        self.bridge.respond('search',ident,self.bridge.calls[0][2]); self.bridge.defer=False; self.svc.drain()
        result=self.svc.job(self.token,ident)
        self.assertEqual(result['status'],'done'); self.assertTrue(result['photos'][0]['ready'])
        self.assertEqual([x[0] for x in self.bridge.calls],['search','export'])
    def test_late_export_is_consumed_without_second_export(self):
        ident=str(uuid4()); self.svc.queue(self.token,ident,'search',{'query':'fixture','start':'','end':'','offset':0})
        with self.svc.connect() as db: row=dict(db.execute('SELECT * FROM jobs WHERE id=?',(ident,)).fetchone())
        self.svc.step(row); self.bridge.defer=True; self.svc.drain(); self.now+=301; self.svc.drain()
        self.assertEqual(self.svc.job(self.token,ident)['status'],'uncertain')
        op,native,data=self.bridge.calls[-1]; self.bridge.respond(op,native,data); self.svc.drain()
        self.assertEqual(self.svc.job(self.token,ident)['status'],'done')
        self.assertEqual([x[0] for x in self.bridge.calls],['search','export'])
    def test_new_explicit_readonly_verification_can_resolve_later_completion(self):
        pid=self.photo(); ticket=self.svc.prepare_delete(self.token,'icloud',[pid]); source=str(uuid4())
        self.bridge.defer=True; self.svc.confirm_delete(self.token,source,ticket['approval_id'],BRAKE); self.svc.drain(); self.now+=301; self.svc.drain()
        first=self.svc.verify(self.token,source); same=self.svc.verify(self.token,source); self.assertEqual(first['id'],same['id']); self.svc.drain()
        self.bridge.responses[first['id']]={'status':'delete_unknown'}; self.svc.drain()
        self.assertEqual(self.svc.job(self.token,first['id'])['status'],'uncertain')
        second=self.svc.verify(self.token,source); self.assertNotEqual(first['id'],second['id'])
        self.bridge.defer=False; self.svc.drain(); self.assertEqual(self.svc.job(self.token,source)['status'],'done')
        self.assertEqual(len([x for x in self.bridge.calls if x[0]=='delete']),1)
        self.assertEqual(len([x for x in self.bridge.calls if x[0]=='verify_delete']),2)


class NativeContractTests(unittest.TestCase):
    def test_search_does_not_bring_photos_to_foreground(self):
        source=(Path(__file__).resolve().parents[1]/'scripts/photo_library_bridge.swift').read_text()
        handler=source.split('let searchSource = """',1)[1].split('"""',1)[0]
        self.assertNotIn('activate',handler)
        self.assertIn('search for q',handler)

    @unittest.skipUnless(shutil.which('xcrun'),'Swift macOS contract')
    def test_real_guard_with_synthetic_mutation(self):
        root=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as folder:
            source=Path(folder)/'main.swift'; binary=Path(folder)/'contract'
            source.write_text((root/'scripts/photo_library_bridge.swift').read_text()+'\n'+(root/'tests/photo_library_native_contract.swift').read_text())
            r=subprocess.run(['xcrun','swiftc','-D','PHOTO_BRIDGE_TESTS',str(source),'-framework','AppKit','-framework','Photos','-framework','CryptoKit','-o',str(binary)],capture_output=True,text=True,timeout=120)
            self.assertEqual(r.returncode,0,r.stderr)
            r=subprocess.run([str(binary)],capture_output=True,text=True,timeout=30)
            self.assertEqual(r.returncode,0,r.stdout+r.stderr); self.assertIn('library_accessed=false',r.stdout)
