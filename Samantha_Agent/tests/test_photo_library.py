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
    def close_unstarted_delete(self,ident,request): return False


class PhotoLibraryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); root=Path(self.tmp.name).resolve()
        self.bridge=FakeBridge(root/'exports'); self.now=100000
        self.svc=PhotoLibrary(root/'state',bridge=self.bridge,clock=lambda:self.now,disk=lambda _:SimpleNamespace(free=5*1024**3),background=False,vision_driver=False)
    def search(self,**options):
        ident=str(uuid4()); self.svc.queue(ident,'search',{'query':'fixture','start':'','end':'','offset':0,**options}); self.svc.drain()
        result=self.svc.job(ident); return ident,result
    def photo(self): return self.search()[1]['photos'][0]['id']
    def test_access_uses_cockpit_without_pairing_and_restores_latest_search(self):
        self.assertFalse(hasattr(self.svc,'pair'))
        self.assertIsNone(self.svc.state()['latest_search'])
        ident,result=self.search()
        latest=self.svc.state()['latest_search']
        self.assertEqual(latest['id'],ident); self.assertEqual(latest['status'],'done')
        self.assertEqual(latest['query'],{'query':'fixture','start':'','end':'','offset':0})
        self.assertEqual(self.svc.job(ident)['photos'],result['photos'])

    def test_search_prepare_metadata_private_and_reuse(self):
        ident,result=self.search(); self.assertEqual(result['status'],'done'); self.assertTrue(result['photos'][0]['ready'])
        self.assertNotIn('private',json.dumps(result)); self.assertNotIn('asset_id',json.dumps(result))
        self.search(); self.assertEqual([x[0] for x in self.bridge.calls],['search','export','search'])
        self.svc.queue(ident,'search',{'query':'fixture','start':'','end':'','offset':0})
        with self.assertRaises(PhotoError): self.svc.queue(ident,'search',{'query':'changed','start':'','end':'','offset':0})
    def test_single_bound_dates_and_inclusive_end(self):
        self.search(start='2026-11-01',end='2026-11-01'); request=self.bridge.calls[0][2]
        self.assertEqual(request['start'],'2026-11-01T00:00:00+01:00'); self.assertEqual(request['end'],'2026-11-02T00:00:00+01:00')
    def test_invalid_query_types_and_selection(self):
        for data in [{'query':True,'start':'','end':'','offset':0},{'query':'a','start':'bad','end':'','offset':0},{'query':'a','start':'','end':'','offset':True}]:
            with self.assertRaises(PhotoError): self.svc.queue(str(uuid4()),'search',data)
        pid=self.photo()
        for ids in [[],[pid,pid],[pid]*21,['../']]:
            with self.assertRaises((PhotoError,NativePhotoError)): self.svc.tray(ids)
    def test_tray_zip_exact_files(self):
        pid=self.photo(); self.svc.tray([pid]); self.assertEqual(len(self.svc.state()['tray']),1)
        with zipfile.ZipFile(io.BytesIO(self.svc.archive([pid]))) as z:
            self.assertEqual(z.namelist(),['fotografie-01.jpg']); self.assertEqual(z.read(z.namelist()[0]),b'fixture-jpeg')
    def test_delete_needs_exact_ticket_phrase_and_selection(self):
        pid=self.photo(); t=self.svc.prepare_delete('icloud',[pid]); ident=str(uuid4())
        for word in ['',True,'ano',BRAKE+' ']:
            with self.assertRaises(PhotoError): self.svc.confirm_delete(ident,t['approval_id'],word)
        self.svc.confirm_delete(ident,t['approval_id'],BRAKE); self.svc.drain()
        self.svc.confirm_delete(ident,t['approval_id'],BRAKE); self.svc.drain()
        self.assertEqual(len([x for x in self.bridge.calls if x[0]=='delete']),1)
        self.assertTrue(self.svc.file(pid,'working').exists())
        self.assertTrue(self.svc.job(ident)['photos'][0]['source_deleted'])
        with self.assertRaises(PhotoError): self.svc.confirm_delete(str(uuid4()),t['approval_id'],BRAKE)
    def test_expired_and_changed_ticket(self):
        pid=self.photo(); t=self.svc.prepare_delete('icloud',[pid]); self.now+=301
        with self.assertRaises(PhotoError): self.svc.confirm_delete(str(uuid4()),t['approval_id'],BRAKE)
        t=self.svc.prepare_delete('icloud',[pid]); self.svc.tray([pid])
        with self.assertRaises(PhotoError): self.svc.confirm_delete(str(uuid4()),t['approval_id'],BRAKE)
    def test_copy_deletion_preserves_library_and_other_files(self):
        pid=self.photo(); self.svc.tray([pid]); outsider=self.bridge.root/'keep.jpg'; outsider.write_bytes(b'keep')
        t=self.svc.prepare_delete('copies',[pid]); ident=str(uuid4()); self.svc.confirm_delete(ident,t['approval_id'],BRAKE); self.svc.drain()
        self.assertEqual(self.svc.job(ident)['status'],'done'); self.assertTrue(outsider.exists()); self.assertFalse(self.svc.state()['tray'])
        self.assertNotIn('delete',[x[0] for x in self.bridge.calls]); self.assertFalse(self.svc.job(ident)['photos'][0]['source_deleted'])
    def test_uncertain_delete_restart_readonly_verification(self):
        pid=self.photo(); t=self.svc.prepare_delete('icloud',[pid]); ident=str(uuid4()); self.bridge.defer=True
        self.svc.confirm_delete(ident,t['approval_id'],BRAKE); self.svc.drain(); self.now+=301
        recovered=PhotoLibrary(self.svc.root,bridge=self.bridge,clock=lambda:self.now,background=False,vision_driver=False); recovered.drain()
        self.assertEqual(recovered.job(ident)['status'],'uncertain'); self.assertEqual(len([x for x in self.bridge.calls if x[0]=='delete']),1)
        self.bridge.defer=False; verify=recovered.verify(ident); recovered.drain()
        self.assertEqual(recovered.job(verify['id'])['status'],'done'); self.assertEqual(len([x for x in self.bridge.calls if x[0]=='delete']),1)
    def test_lost_submit_does_not_relaunch(self):
        self.bridge.defer=True; ident,_=self.search(); count=len(self.bridge.calls)
        self.svc.drain(); self.assertEqual(count,len(self.bridge.calls))

    def test_queue_time_does_not_use_up_native_confirmation_time(self):
        pid=self.photo()
        ticket=self.svc.prepare_delete('icloud',[pid])
        source=str(uuid4())
        self.svc.confirm_delete(source,ticket['approval_id'],BRAKE)
        self.now+=600
        self.bridge.defer=True
        self.svc.drain()
        self.assertEqual(self.svc.job(source)['status'],'running')
        self.now+=299
        self.svc.drain()
        self.assertEqual(self.svc.job(source)['status'],'running')
        self.now+=2
        self.svc.drain()
        self.assertEqual(self.svc.job(source)['status'],'uncertain')
        self.assertEqual(sum(op=='delete' for op,_,_ in self.bridge.calls),1)

    def test_inflight_review_is_served_before_a_queued_delete(self):
        pilot=self.svc.review.start(str(uuid4()))['id']
        self.bridge.defer=True
        self.svc.drain()
        with self.svc.connect() as db:
            later=str(uuid4())
            self.svc._insert_job(db,later,'delete',{})
        self.svc.drain()
        self.assertEqual(self.svc.job(later)['status'],'queued')
        self.assertEqual(self.svc.job(pilot)['status'],'running')
        self.assertEqual([op for op,_,_ in self.bridge.calls],['review_catalog'])

    def test_unstarted_delete_needs_native_fence_and_fresh_confirmation(self):
        pid=self.photo()
        first=self.svc.prepare_delete('icloud',[pid])
        overlapping=self.svc.prepare_delete('icloud',[pid])
        source=str(uuid4())
        self.svc.confirm_delete(source,first['approval_id'],BRAKE)
        with self.assertRaises(PhotoError):
            self.svc.confirm_delete(str(uuid4()),overlapping['approval_id'],BRAKE)
        self.bridge.defer=True
        self.svc.drain();self.now+=301;self.svc.drain()
        with self.assertRaises(PhotoError):self.svc.prepare_delete('icloud',[pid])
        native=NativePhotoBridge(self.bridge.root)
        def submit_source(ident, request):
            folder=native.root/'requests'/ident
            folder.mkdir(parents=True)
            (folder/'submission.json').write_text(json.dumps({'submitted':True}))
            (folder/'request.json').write_text(json.dumps({'operation':'delete','schema':1,'request_id':ident,**request}))
            return folder
        request=next(d for op,_,d in self.bridge.calls if op=='delete')
        directory=submit_source(source,request)
        with self.assertRaises(NativePhotoError):
            native.close_unstarted_delete(source,dict(request,approval_id=str(uuid4())))
        self.bridge.close_unstarted_delete=native.close_unstarted_delete
        self.assertEqual(self.svc.verify(source)['status'],'not_started')
        self.assertTrue(native.close_unstarted_delete(source,request))
        self.assertEqual(json.loads((directory/'started.json').read_text()),{'started':False,'closed_unstarted':source})
        for marker in ('started.json','delete_attempt.json','response.json'):
            other=str(uuid4());directory=submit_source(other,request)
            (directory/marker).write_text(json.dumps({'started':True}))
            self.assertFalse(native.close_unstarted_delete(other,request))
        self.assertEqual(self.svc.job(source)['status'],'not_started')
        self.assertEqual(self.svc.prepare_delete('icloud',[pid])['photos'][0]['source_deleted'],False)
        self.svc.confirm_delete(source,first['approval_id'],BRAKE)
        self.svc.drain()
        self.assertEqual(sum(op=='delete' for op,_,_ in self.bridge.calls),1)

    def test_delayed_photos_result_triggers_one_readonly_check(self):
        pid=self.photo()
        source=str(uuid4())
        self.svc.confirm_delete(source,self.svc.prepare_delete('icloud',[pid])['approval_id'],BRAKE)
        original=self.bridge.respond
        def respond(op,ident,data):
            if op=='delete':
                return {'status':'delete_unknown','attempted':True}
            return original(op,ident,data)
        self.bridge.respond=respond
        self.svc.drain();self.svc.drain()
        self.assertEqual(self.svc.job(source)['status'],'done')
        self.assertEqual([op for op,_,_ in self.bridge.calls if 'delete' in op],['delete','verify_delete'])
    def test_quota_and_disk_stop_export(self):
        self.bridge.used=QUOTA; _,r=self.search(); self.assertEqual(r['status'],'failed'); self.assertEqual(len(self.bridge.calls),1)
    def test_changed_photo_requires_fresh_copy(self):
        pid=self.photo(); old=self.svc.file(pid,'working'); self.bridge.snapshot['fingerprint']='b'*64
        _,r=self.search(); self.assertEqual(r['photos'][0]['id'],pid); self.assertTrue(old.exists()); self.assertNotEqual(old,self.svc.file(pid,'working'))
    def test_symlink_and_escape_files_blocked(self):
        real=self.bridge.root.parent/'private'; real.write_bytes(b'private'); self.bridge.root.mkdir(exist_ok=True)
        (self.bridge.root/'link').symlink_to(real)
        for p in ['../private','link']:
            with self.assertRaises(NativePhotoError): self.bridge.file(p)
    def test_original_is_explicit(self):
        pid=self.photo(); ident=str(uuid4()); self.svc.queue(ident,'original',{'ids':[pid]}); self.svc.drain()
        self.assertEqual(self.bridge.calls[-1][2]['variant'],'original'); self.assertTrue(self.svc.job(ident)['photos'][0]['original_ready'])
    def test_bridge_rejects_bad_ids_paths_and_duplicate_content(self):
        bridge=NativePhotoBridge(self.bridge.root)
        with self.assertRaises(NativePhotoError): bridge.result('../')
        with self.assertRaises(NativePhotoError): bridge.file('../secret')

    def test_partial_copy_delete_is_never_automatically_repeated(self):
        pid=self.photo(); ticket=self.svc.prepare_delete('copies',[pid]); ident=str(uuid4())
        self.svc.confirm_delete(ident,ticket['approval_id'],BRAKE)
        original_unlink=Path.unlink; calls=[]
        def interrupted(path,*args,**kwargs):
            calls.append(path)
            if len(calls)>1: raise OSError('simulated interruption')
            return original_unlink(path,*args,**kwargs)
        with patch.object(Path,'unlink',interrupted): self.svc.drain()
        self.assertEqual(self.svc.job(ident)['status'],'uncertain')
        self.svc.drain(); self.assertEqual(len(calls),2)
        with self.assertRaises(PhotoError): self.svc.verify(ident)
        self.assertTrue(calls[1].exists())
        calls[1].unlink(); self.svc.verify(ident)
        self.assertEqual(self.svc.job(ident)['status'],'done')
    def test_copy_ticket_refuses_modified_file(self):
        pid=self.photo(); ticket=self.svc.prepare_delete('copies',[pid]); self.svc.file(pid,'working').write_bytes(b'changed')
        with self.assertRaises(PhotoError): self.svc.confirm_delete(str(uuid4()),ticket['approval_id'],BRAKE)
    def test_native_submission_is_durable_and_not_relaunched(self):
        native=NativePhotoBridge(self.bridge.root); ident=str(uuid4()); native.root.mkdir(parents=True)
        with patch.object(native,'_build_info',return_value=native.root/'fixture.app'),patch.object(native,'_run',return_value='') as launch:
            self.assertIsNone(native.submit('status',ident,{})); self.assertIsNone(native.submit('status',ident,{})); self.assertEqual(launch.call_count,1)
            self.assertEqual(launch.call_args.args[0][:5], ['/usr/bin/open','-g','-n','-a',native.root/'fixture.app'])
            with self.assertRaises(NativePhotoError): native.submit('authorize',ident,{})
            with self.assertRaises(NativePhotoError): native.submit('status',ident,{'operation':'delete'})
        self.assertTrue((native.root/'requests'/ident/'submission.json').exists())
    def test_text_search_opens_photos_in_background_once_before_helper(self):
        native=NativePhotoBridge(self.bridge.root); ident=str(uuid4()); native.root.mkdir(parents=True)
        with patch.object(native,'_build_info',return_value=native.root/'fixture.app'),patch.object(native,'_run',return_value='') as launch:
            native.submit('search',ident,{'query':'fixture'})
            native.submit('search',ident,{'query':'fixture'})
            self.assertEqual(launch.call_count,2)
            self.assertEqual(launch.call_args_list[0].args[0],['/usr/bin/open','-g','-b','com.apple.Photos'])
            self.assertEqual(launch.call_args_list[1].args[0][:5],['/usr/bin/open','-g','-n','-a',native.root/'fixture.app'])

    def test_native_tampered_response_rejected(self):
        native=NativePhotoBridge(self.bridge.root); ident=str(uuid4()); folder=native.root/'requests'/ident; folder.mkdir(parents=True)
        (folder/'request.json').write_text(json.dumps({'operation':'delete'}))
        (folder/'response.json').write_text(json.dumps({'schema':1,'request_id':ident,'operation':'delete','bundle_identifier':'com.samantha.photo-library','library_writes':False}))
        with self.assertRaises(NativePhotoError): native.result(ident)

    def test_late_search_result_resumes_original_pipeline_without_relaunch(self):
        self.bridge.defer=True; ident,_=self.search(); self.now+=301; self.svc.drain()
        self.assertEqual(self.svc.job(ident)['status'],'uncertain')
        self.bridge.respond('search',ident,self.bridge.calls[0][2]); self.bridge.defer=False; self.svc.drain()
        result=self.svc.job(ident)
        self.assertEqual(result['status'],'done'); self.assertTrue(result['photos'][0]['ready'])
        self.assertEqual([x[0] for x in self.bridge.calls],['search','export'])
    def test_late_export_is_consumed_without_second_export(self):
        ident=str(uuid4()); self.svc.queue(ident,'search',{'query':'fixture','start':'','end':'','offset':0})
        with self.svc.connect() as db: row=dict(db.execute('SELECT * FROM jobs WHERE id=?',(ident,)).fetchone())
        self.svc.step(row); self.bridge.defer=True; self.svc.drain(); self.now+=301; self.svc.drain()
        self.assertEqual(self.svc.job(ident)['status'],'uncertain')
        op,native,data=self.bridge.calls[-1]; self.bridge.respond(op,native,data); self.svc.drain()
        self.assertEqual(self.svc.job(ident)['status'],'done')
        self.assertEqual([x[0] for x in self.bridge.calls],['search','export'])
    def test_new_explicit_readonly_verification_can_resolve_later_completion(self):
        pid=self.photo(); ticket=self.svc.prepare_delete('icloud',[pid]); source=str(uuid4())
        self.bridge.defer=True; self.svc.confirm_delete(source,ticket['approval_id'],BRAKE); self.svc.drain(); self.now+=301; self.svc.drain()
        first=self.svc.verify(source); same=self.svc.verify(source); self.assertEqual(first['id'],same['id']); self.svc.drain()
        self.bridge.responses[first['id']]={'status':'delete_unknown'}; self.svc.drain()
        self.assertEqual(self.svc.job(first['id'])['status'],'uncertain')
        second=self.svc.verify(source); self.assertNotEqual(first['id'],second['id'])
        self.bridge.defer=False; self.svc.drain(); self.assertEqual(self.svc.job(source)['status'],'done')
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

class VisionFakeBridge(FakeBridge):
    def __init__(self,root,count):
        super().__init__(root);self.count=count;self.missing=set()
    def catalog(self,response):
        return [{**self.snapshot,'asset_id':str(i),'fingerprint':f'{i:064x}'} for i in range(self.count)]
    def inspection_file(self,relative):return self.root/'inspection'/relative
    def respond(self,op,ident,data):
        if op=='catalog':r={'status':'catalog_ready','catalog':'fixture','sha256':'a'*64,'total':self.count}
        elif op=='preview':
            rows=[]
            for i,x in enumerate(data['items']):
                if x['asset_id'] in self.missing:rows.append({'asset_id':x['asset_id'],'unavailable':True});continue
                rel=data['scan_id']+'/slot'+str(i)+'.jpg';p=self.inspection_file(rel);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(x['asset_id'])
                rows.append({**self.snapshot,**x,'file':rel,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
            r={'status':'preview_ready','items':rows}
        elif op=='export':
            rows=[]
            for item in data['items']:
                rel=ident+'/'+item['asset_id']+'.jpg';p=self.file(rel);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b'jpeg-'+item['asset_id'].encode())
                small=self.file(ident+'/'+item['asset_id']+'.thumb.jpg');small.write_bytes(b'thumb')
                rows.append({'asset_id':item['asset_id'],'file':rel,'thumb':str(small.relative_to(self.root)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
            r={'status':'export_finished','items':rows}
        else:return super().respond(op,ident,data)
        self.responses[ident]=r;return r

class VisionFakeDriver:
    def __init__(self):self.seen=[];self.defer=False;self.pending=None;self.after=None
    def policy(self):return {'policy_digest':'fixture-policy','credits_per_image':.01}
    def run(self,folder,query,paths,selected):
        folder.mkdir(parents=True,exist_ok=True);(folder/'intent.json').write_text('{}')
        numbers=[int(p.read_text()) for p in paths];self.seen.extend(numbers)
        result={'items':[{'number':i+1,'verdict':'match' if n<61 or n==2200 else 'no','score':100 if n==2200 else n%90,'reason':str(n)} for i,n in enumerate(numbers)],'credits':.01}
        if self.after:self.after()
        if self.defer:self.pending=result;raise RuntimeError('uncertain paid transport')
        return result
    def recover(self,folder):return self.pending

class VisionScanTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name).resolve()
        self.bridge=VisionFakeBridge(self.root/'native',2201);self.driver=VisionFakeDriver()
        self.svc=PhotoLibrary(self.root/'state',bridge=self.bridge,vision_driver=self.driver,background=False)
    def quote(self):
        ident=str(uuid4());self.svc.queue(ident,'search',{'query':'bílý pták','start':'2000-01-01','end':'2026-11-30','offset':0});self.svc.drain();j=self.svc.job(ident)
        self.assertEqual(j['status'],'awaiting_start');return ident,j
    def start(self,ident,j):self.svc.vision.control(ident,'start',j['quote']);self.svc.drain();return self.svc.job(ident)
    def test_scans_beyond_2000_and_keeps_best_50_after_all_images(self):
        ident,j=self.quote();self.assertEqual(j['total'],2201);self.assertFalse(self.driver.seen)
        with self.assertRaises(Exception):self.svc.vision.control(ident,'start','stale quote')
        result=self.start(ident,j);self.assertEqual(result['status'],'done');self.assertEqual(result['processed'],2201);self.assertEqual(self.driver.seen,list(range(2201)))
        self.assertEqual(len(result['photos']),50);self.assertEqual(result['photos'][0]['reason'],'2200');self.assertTrue(all(p['ready'] for p in result['photos']))
        self.assertNotIn('search',[x[0] for x in self.bridge.calls])
        self.assertTrue(all(x[2].get('query','')=='' for x in self.bridge.calls))
        calls=len(self.driver.seen);ident2,j2=self.quote();cached=self.start(ident2,j2)
        self.assertEqual(cached['cached'],2201);self.assertEqual(len(self.driver.seen),calls)
    def test_stop_and_resume_preserve_exact_snapshot(self):
        self.bridge.count=17;ident,j=self.quote()
        self.driver.after=lambda:self.svc.vision.control(ident,'stop','')
        stopped=self.start(ident,j);self.assertEqual(stopped['status'],'paused');self.assertEqual(len(self.driver.seen),8)
        self.driver.after=None;self.svc.vision.control(ident,'resume','');self.svc.drain()
        self.assertEqual(self.svc.job(ident)['status'],'done');self.assertEqual(self.driver.seen,list(range(17)))
    def test_uncertain_paid_result_is_read_back_without_second_call(self):
        self.bridge.count=3;self.driver.defer=True;ident,j=self.quote();result=self.start(ident,j)
        self.assertEqual(result['status'],'uncertain');self.assertEqual(len(self.driver.seen),3)
        self.svc.vision.control(ident,'resume','');self.svc.drain()
        result=self.svc.job(ident);self.assertEqual(result['status'],'done');self.assertEqual(result['processed'],3);self.assertEqual(len(self.driver.seen),3)
    def test_missing_photo_is_partial_not_successful_empty_search(self):
        self.bridge.count=5;self.bridge.missing={'2'};ident,j=self.quote();result=self.start(ident,j)
        self.assertEqual(result['status'],'partial');self.assertEqual(result['unavailable'],1);self.assertEqual(result['processed'],4)
    def test_same_batch_reconciliation_does_not_double_charge_or_duplicate_results(self):
        self.bridge.count=3;ident,j=self.quote();self.start(ident,j)
        with self.svc.connect() as db:
            row=dict(db.execute('SELECT * FROM jobs WHERE id=?',(ident,)).fetchone())
        # Reconcile a final native result again, as after a crash before phase advancement.
        row['phase']='vision_final';row['payload']=json.dumps({**json.loads(row['payload']),'_exported':0});row['native_id']=str(__import__('uuid').uuid5(__import__('uuid').UUID(ident),'final'));row['launched']=1
        self.svc.vision.step(row);self.svc.drain();result=self.svc.job(ident)
        self.assertEqual(len(result['photos']),3);self.assertEqual(len(set(p['id'] for p in result['photos'])),3)

class VisionOutputTests(unittest.TestCase):
    def test_incomplete_duplicate_or_unbounded_model_answers_are_rejected(self):
        from app.photo_library_vision import parse
        valid={'number':1,'verdict':'match','score':90,'reason':'Bílý pták na vodě.'}
        self.assertEqual(parse(json.dumps({'items':[valid]}),1),[valid])
        for rows,count in [([valid,valid],2),([],1),([{**valid,'score':True}],1),([{**valid,'reason':'x'*241}],1),([{**valid,'number':2}],1)]:
            with self.assertRaises(ValueError):parse(json.dumps({'items':rows}),count)

class TerraDriverProtocolTests(unittest.TestCase):
    def test_one_paid_turn_and_read_only_recovery_with_original_identity(self):
        from app.photo_library_vision import TerraDriver
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);root=Path(tmp.name).resolve();image=root/'input.jpg';image.write_bytes(b'fixture')
        selected={'role':'photo_search','model':'fixture','reasoning_effort':'medium','policy_digest':'a'*64}
        calls=[];answer=json.dumps({'items':[{'number':1,'verdict':'match','score':90,'reason':'Bílý pták.'}]})
        class Client:
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def read_effective_config(self,**kw):return {'mcp_servers':{'private':{}},'permissions':{}}
            def start_thread(self,**kw):
                calls.append(('thread',kw));self.assert_options=kw;return 'original-thread'
            def send_text(self,**kw):
                calls.append(('turn',kw));kw['on_turn_accepted']('original-turn');raise OSError('lost response')
            @property
            def transport(self):return self
            def request(self,method,args):
                calls.append((method,args));return {'thread':{'id':'original-thread','turns':[{'id':'original-turn','status':'completed','items':[{'type':'userMessage','clientId':'photo-batch'},{'type':'agentMessage','phase':'final_answer','text':answer}]}]}}
        driver=TerraDriver(client_factory=Client);folder=root/'batch'
        with patch('app.photo_library_vision.agent_roles.assert_current',return_value=selected):
            with self.assertRaises(OSError):driver.run(folder,'bílý pták',[image],selected)
            with self.assertRaises(ValueError):driver.run(folder,'bílý pták',[image],selected)
        result=driver.recover(folder);self.assertEqual(result['items'][0]['verdict'],'match')
        self.assertEqual([x[0] for x in calls],['thread','turn','thread/read'])
        options=calls[0][1];self.assertFalse(options['config_overrides']['features']['shell_tool']);self.assertFalse(options['config_overrides']['mcp_servers']['private']['enabled'])
        self.assertTrue((folder/'intent.json').exists())

    def test_committed_batch_is_not_charged_twice_after_progress_failure(self):
        t=VisionScanTests();t.setUp();self.addCleanup(t.doCleanups);t.bridge.count=3;ident,j=t.quote()
        original=t.svc.vision.progress;failed=[False]
        def interrupted(job,**kw):
            with t.svc.connect() as db:applied=db.execute('SELECT count(*) FROM vision_applied').fetchone()[0]
            if applied and not failed[0]:failed[0]=True;raise OSError('crash after atomic batch commit')
            return original(job,**kw)
        t.svc.vision.progress=interrupted;t.start(ident,j);t.svc.vision.progress=original
        t.svc.vision.control(ident,'resume','');t.svc.drain();result=t.svc.job(ident)
        self.assertEqual(result['status'],'done');self.assertEqual(result['spent_credits'],.01);self.assertEqual(t.driver.seen,[0,1,2])


class VisionActivationRecoveryTests(unittest.TestCase):
    def test_copied_accepted_probe_never_creates_a_new_paid_trial(self):
        from app.photo_library_vision import probe_photo_role,PROTOCOL
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);root=Path(tmp.name).resolve()
        source=Path(__file__).resolve().parents[1]/'config/agent_roles.json';config=root/'config/agent_roles.json';config.parent.mkdir();config.write_bytes(source.read_bytes())
        from app.communication import agent_roles
        policy=agent_roles.load_role(config,role=agent_roles.PHOTO_ROLE)
        selected={'role':'photo_search','model':policy['preferred_model'],'reasoning_effort':'medium','policy_digest':policy['policy_digest'],'fallback':False}
        target=root/policy['approved_models'][0]['dry_run_evidence'];target.parent.mkdir(parents=True)
        proof={'accepted':True,'protocol':PROTOCOL,'selection':selected,'credits_per_image':.1};target.write_text(json.dumps(proof))
        with patch('app.photo_library_vision.TerraDriver.policy',return_value=selected),patch('app.photo_library_vision.TerraDriver.run') as paid:
            self.assertEqual(probe_photo_role(confirmed=True,roles_path=config),proof);paid.assert_not_called()
    def test_stop_and_resume_catalog_before_paid_scope_approval(self):
        t=VisionScanTests();t.setUp();self.addCleanup(t.doCleanups);t.bridge.count=3;t.bridge.defer=True
        ident=str(uuid4());t.svc.queue(ident,'search',{'query':'pták','start':'2000-01-01','end':'2026-11-30','offset':0});t.svc.drain()
        op,native,request=t.bridge.calls[-1];t.svc.vision.control(ident,'stop','');t.svc.drain();self.assertEqual(t.svc.job(ident)['status'],'paused')
        t.bridge.defer=False;t.bridge.respond(op,native,request);t.svc.vision.control(ident,'resume','');t.svc.drain()
        self.assertEqual(t.svc.job(ident)['status'],'awaiting_start');self.assertEqual(t.driver.seen,[])

class VisionNativeAuthorizationTests(unittest.TestCase):
    def test_native_catalog_authorization_refreshes_ui_state(self):
        t=VisionScanTests();t.setUp();self.addCleanup(t.doCleanups)
        original=t.bridge.respond
        def denied(op,ident,data):
            if op=='catalog':
                r={'status':'authorization_required','authorization':'not_determined'};t.bridge.responses[ident]=r;return r
            return original(op,ident,data)
        t.bridge.respond=denied
        ident=str(uuid4());t.svc.queue(ident,'search',{'query':'pták','start':'2000-01-01','end':'2026-11-30','offset':0});t.svc.drain()
        self.assertEqual(t.svc.state()['authorization'],'not_determined');self.assertEqual(t.svc.job(ident)['status'],'failed');self.assertFalse(t.driver.seen)
    def test_new_native_binary_gets_its_own_authorization_request(self):
        import scripts.photo_library as cli
        from contextlib import redirect_stdout
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);root=Path(tmp.name).resolve()
        bridge=SimpleNamespace(root=root,_build_info=lambda:None,result=lambda _: {'status':'authorization_finished','authorization':'authorized'})
        requests=[]
        bridge.submit=lambda op,ident,data:requests.append(ident) or None
        (root/'build.json').write_text(json.dumps({'binary_sha256':'a'*64}))
        with patch.object(cli,'NativePhotoBridge',return_value=bridge),patch('sys.argv',['photo_library.py','authorize','--confirmed']),redirect_stdout(io.StringIO()):
            cli.main();cli.main();self.assertEqual(len(requests),1)
            (root/'build.json').write_text(json.dumps({'binary_sha256':'b'*64}));cli.main();cli.main();self.assertEqual(len(requests),2)
        self.assertNotEqual(requests[0],requests[1]);self.assertEqual(len(list((root/'authorization_builds').glob('*.json'))),2)


class CaptionPilotTests(unittest.TestCase):
    def setUp(self):
        from app.photo_library_captions import CaptionPilot, CaptionDriver, CaptionSearchDriver
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name).resolve();self.bridge=VisionFakeBridge(self.root/'native',12)
        self.selected={'role':'photo_search','model':'fixture','reasoning_effort':'medium','policy_digest':'a'*64}
        self.calls=[];self.lost=False;self.ready=True
        test=self
        class Driver(CaptionDriver):
            def policy(self):return test.selected
            def run(self,folder,query,paths,selected):
                test.calls.append(('caption',len(paths)));folder.mkdir(parents=True,exist_ok=True)
                items=[test.caption(i+1) for i in range(len(paths))]
                (folder/'intent.json').write_text('{}');(folder/'result.json').write_text(json.dumps({'items':items,'credits':.2}))
                if test.lost:raise OSError('lost response')
                return {'items':items,'credits':.2}
            def recover(self,folder):
                test.calls.append(('recover',0))
                return json.loads((folder/'result.json').read_text()) if test.ready else None
        class Search(CaptionSearchDriver):
            def policy(self):return test.selected
            def run(self,folder,query,paths,selected):
                test.calls.append(('text',len(paths)));data=json.loads(query)
                return {'items':[{'number':r['number'],'verdict':'match','score':85,'reason':'Popis uvádí labuť.'} for r in data['captions']],'credits':.01}
        class Verifier:
            def protocol_digest(self):return 'verify-fixture'
            def run(self,folder,query,paths,selected):
                test.calls.append(('verify',len(paths)))
                return {'items':[{'number':i+1,'verdict':'match','score':90,'reason':'Bílý pták.'} for i in range(len(paths))],'credits':.02}
        class Index:
            def sync(self,documents):self.documents=documents;return {'changed':0,'encoded_unique_texts':0}
            def search(self,query,**kw):
                return {'encoder_identity':'fixture-local','generation':1,'credits':0,'paid_calls':0,'image_inputs':0,'seconds':.001,
                        'candidates':[{'key':x['key'],'rank':i+1,'score':1/(61+i)} for i,x in enumerate(self.documents[:kw['limit']])]}
        self.pilot=CaptionPilot(self.root/'pilot',bridge=self.bridge,driver=Driver(),search_driver=Search(),verifier=Verifier(),index_client=Index())
        self.samples=[{**self.bridge.snapshot,'asset_id':str(i),'fingerprint':f'{i:064x}'} for i in range(12)]
        self.ident=str(uuid4())
    def caption(self,number=1):
        return {'number':number,'description':'Bílý pták na vodě, pravděpodobně labuť.',
                'objects':[{'name':'pták','color':'bílá','attributes':['dlouhý krk'],'location':'na vodě'}],
                'scene':'vodní hladina','visible_text':[],'uncertainties':['Druh není jistý.']}
    def prepare(self,count=12):
        from app.photo_library_vision import digest
        manifest=self.pilot.prepare(self.ident,self.samples[:count]);return digest(manifest)
    def test_reusable_captions_and_meaning_search_use_no_image_inputs(self):
        approved=self.prepare();report=self.pilot.run(self.ident,approved_digest=approved,confirmed=True)
        self.assertEqual(report['status'],'done');self.assertEqual(len(report['items']),12)
        again=self.pilot.run(self.ident,approved_digest=approved,confirmed=True);self.assertEqual(again,report)
        first=self.pilot.search(self.ident,'bílý pták',confirmed=True)
        self.assertEqual(first['image_inputs'],0);self.assertEqual(len(first['candidates']),4)
        self.assertEqual(len(first['uncertain_candidates']),8);self.assertEqual(first['paid_calls'],0)
        self.assertEqual(self.pilot.search(self.ident,'bílý pták',confirmed=True),first)
        self.pilot.search(self.ident,'labuť',confirmed=True)
        self.assertEqual(self.calls,[('caption',8),('caption',4)])
    def test_lost_caption_result_reads_original_without_second_paid_turn(self):
        approved=self.prepare(2);self.lost=True
        report=self.pilot.run(self.ident,approved_digest=approved,confirmed=True);self.assertEqual(report['status'],'uncertain')
        self.ready=False
        self.assertEqual(self.pilot.run(self.ident,approved_digest=approved,confirmed=True)['status'],'uncertain')
        self.ready=True
        self.assertEqual(self.pilot.run(self.ident,approved_digest=approved,confirmed=True)['status'],'done')
        self.assertEqual(self.calls,[('caption',2),('recover',0),('recover',0)])
    def test_new_pilot_only_pays_for_one_new_image_and_preserves_cached_numbering(self):
        approved=self.prepare(2);self.pilot.run(self.ident,approved_digest=approved,confirmed=True)
        from app.photo_library_vision import digest
        ident=str(uuid4());manifest=self.pilot.prepare(ident,self.samples[:3])
        report=self.pilot.run(ident,approved_digest=digest(manifest),confirmed=True)
        self.assertEqual(report['status'],'done');self.assertEqual(self.calls,[('caption',2),('caption',1)])
        self.assertEqual(report['paid_image_count'],1)
        self.assertEqual([x['caption']['number'] for x in report['items']],[1,2,3])
    def test_other_pilot_cannot_repeat_an_unresolved_image_description(self):
        approved=self.prepare(2);self.lost=True
        self.pilot.run(self.ident,approved_digest=approved,confirmed=True)
        from app.photo_library_vision import digest
        ident=str(uuid4());manifest=self.pilot.prepare(ident,self.samples[:2])
        report=self.pilot.run(ident,approved_digest=digest(manifest),confirmed=True)
        self.assertEqual(report['status'],'failed');self.assertEqual(self.calls,[('caption',2)])
    def test_visual_verification_is_bound_to_exact_text_result_and_is_not_repeated(self):
        from app.photo_library_vision import digest
        approved=self.prepare(3);self.pilot.run(self.ident,approved_digest=approved,confirmed=True)
        text=self.pilot.search(self.ident,'bílý pták',confirmed=True)
        with self.assertRaises(ValueError):self.pilot.verify(self.ident,'bílý pták',approved_search_digest='x',confirmed=True)
        result=self.pilot.verify(self.ident,'bílý pták',approved_search_digest=digest(text),confirmed=True)
        self.assertEqual(result['image_inputs'],3)
        self.assertEqual(self.pilot.verify(self.ident,'bílý pták',approved_search_digest=digest(text),confirmed=True),result)
        self.assertEqual(self.calls,[('caption',3),('verify',3)])
    def test_legacy_text_path_cannot_start_another_paid_turn(self):
        approved=self.prepare(2);self.pilot.run(self.ident,approved_digest=approved,confirmed=True)
        with self.assertRaises(ValueError):self.pilot.legacy_search(self.ident,'bílý pták',confirmed=True)
        self.assertEqual(self.calls,[('caption',2)])
    def test_approval_sample_limit_and_fingerprint_drift_block_paid_calls(self):
        approved=self.prepare(2)
        for kw in [{'approved_digest':approved},{'approved_digest':'b'*64,'confirmed':True}]:
            with self.assertRaises(ValueError):self.pilot.run(self.ident,**kw)
        changed=[dict(x) for x in self.samples[:2]];changed[0]['fingerprint']='c'*64
        with self.assertRaises(ValueError):self.pilot.prepare(self.ident,changed)
        with self.assertRaises(ValueError):self.pilot.prepare(str(uuid4()),self.samples+[dict(self.samples[0],asset_id='extra')])
        self.assertEqual(self.calls,[])
    def test_missing_or_changed_image_never_reaches_model(self):
        approved=self.prepare(2);self.bridge.missing={'0'}
        with self.assertRaises(ValueError):self.pilot.run(self.ident,approved_digest=approved,confirmed=True)
        self.assertEqual(self.calls,[])
    def test_caption_schema_rejects_duplicate_missing_and_invented_fields(self):
        from app.photo_library_captions import parse_captions
        valid=self.caption()
        self.assertEqual(parse_captions(json.dumps({'items':[valid]}),1),[valid])
        for rows,count in [([valid,valid],2),([],1),([{**valid,'identity':'invented'}],1),([{**valid,'description':''}],1),([{**valid,'number':True}],1)]:
            with self.assertRaises(ValueError):parse_captions(json.dumps({'items':rows}),count)
    def test_status_is_read_only_even_before_first_preparation(self):
        from app.photo_library_captions import caption_pilot_status
        absent=self.root/'absent'
        self.assertEqual(caption_pilot_status(absent),{'status':'not_prepared','caption_count':0})
        self.assertFalse(absent.exists())
    def test_caption_receipt_cannot_be_recovered_as_other_protocol(self):
        from app.photo_library_captions import CaptionDriver,CaptionSearchDriver
        driver=CaptionDriver();ranker=CaptionSearchDriver()
        with self.assertRaises(ValueError):ranker.check_protocol({'protocol_digest':driver.protocol_digest()})

    def test_real_text_transport_recovers_all_rows_without_images_or_second_turn(self):
        from app.photo_library_captions import CaptionSearchDriver
        calls=[];data=json.dumps({'query':'bílý pták','captions':[{'number':i+1,'caption':self.caption()} for i in range(3)]})
        answer=json.dumps({'items':[{'number':i+1,'verdict':'match','score':80,'reason':'Labuť.'} for i in range(3)]})
        class Client:
            def __enter__(self):return self
            def __exit__(self,*a):pass
            def read_effective_config(self,**kw):return {'mcp_servers':{}}
            def start_thread(self,**kw):calls.append(('thread',kw));return 'text-thread'
            def send_text(self,**kw):
                calls.append(('turn',kw));kw['on_turn_accepted']('text-turn');raise OSError('lost')
            @property
            def transport(self):return self
            def request(self,method,args):
                calls.append((method,args));return {'thread':{'id':'text-thread','turns':[{'id':'text-turn','status':'completed','items':[{'type':'userMessage','clientId':'photo-text-batch'},{'type':'agentMessage','phase':'final_answer','text':answer}]}]}}
        driver=CaptionSearchDriver(client_factory=Client);folder=self.root/'text-batch'
        with patch('app.photo_library_vision.agent_roles.assert_current',return_value=self.selected):
            with self.assertRaises(OSError):driver.run(folder,data,[],self.selected)
            with self.assertRaises(ValueError):driver.run(folder,data,[],self.selected)
        self.assertEqual(len(driver.recover(folder)['items']),3)
        self.assertEqual([x[0] for x in calls],['thread','turn','thread/read'])
        self.assertEqual(calls[1][1]['local_image_paths'],())
        self.assertEqual(list((folder/'inputs').iterdir()),[])


class LocalCaptionIndexTests(unittest.TestCase):
    def setUp(self):
        import numpy as np
        from app.photo_library_caption_index import CaptionIndex
        self.np=np;self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name).resolve();self.calls=[];test=self
        class Encoder:
            identity='synthetic-unit-encoder'
            def encode(self,texts,kind):
                test.calls.append((kind,len(texts)))
                vectors=[]
                for text in texts:
                    row=np.zeros(384,dtype='<f4')
                    row[0 if any(x in text.lower() for x in ['labuť','pernatý']) else 1]=1;vectors.append(row)
                return {'vectors':vectors,'owners':list(range(len(texts))),'truncated':False}
        self.index=CaptionIndex(self.root/'index.sqlite3',Encoder())
    def document(self,key,description,day='2026-11-01'):
        return {'key':key,'caption':{'description':description,'objects':[],'scene':'','visible_text':[],'uncertainties':[]},
                'snapshot':{'asset_id':key,'fingerprint':'a'*64,'created_at':day+'T12:00:00Z'}}
    def test_incremental_index_reuses_duplicate_text_and_only_embeds_new_content(self):
        documents=[self.document('a','Na jezeře pluje labuť.'),self.document('b','Na jezeře pluje labuť.')]
        first=self.index.sync(documents);again=self.index.sync(documents)
        self.assertEqual(first['encoded_unique_texts'],1);self.assertEqual(again['changed'],0)
        self.assertEqual(self.calls,[('passage',1)])
        self.index.sync([self.document('a','Červené auto u domu.')])
        self.assertEqual(self.calls,[('passage',1),('passage',1)])
        rows=self.index.search('labuť',mode='lexical')['candidates']
        self.assertEqual([x['key'] for x in rows],['b'])
    def test_semantic_query_works_without_lexical_match_and_costs_zero(self):
        self.index.sync([self.document('bird','Na jezeře pluje labuť.'),self.document('car','Červené auto u domu.')])
        self.assertEqual(self.index.search('pernatý tvor',mode='lexical')['candidates'],[])
        result=self.index.search('pernatý tvor',mode='semantic',limit=1)
        self.assertEqual(result['candidates'][0]['key'],'bird');self.assertEqual(result['paid_calls'],0)
        self.assertEqual(result['credits'],0);self.assertEqual(result['image_inputs'],0)
    def test_partial_word_hits_do_not_receive_lexical_boost(self):
        self.index.sync([self.document('cup','Bílý hrnek.'),self.document('dark','Černý pták.'),self.document('bird','Bílý pták.')])
        result=self.index.search('bílý pták',mode='lexical')
        self.assertEqual([x['key'] for x in result['candidates']],['bird'])
    def test_scope_and_period_are_applied_before_candidate_limit(self):
        self.index.sync([self.document('old','Na vodě je labuť.','2020-01-01'),self.document('new','Na vodě je labuť.'),self.document('other','Na vodě je labuť.')])
        result=self.index.search('labuť',allowed_keys=['old','new'],start='2026-11-01',end='2026-11-30',limit=1)
        self.assertEqual(result['scope_documents'],1);self.assertEqual(result['candidates'][0]['key'],'new')
        self.assertEqual(self.index.search('labuť',allowed_keys=[])['candidates'],[])
    def test_external_update_invalidates_warm_vector_cache(self):
        from app.photo_library_caption_index import CaptionIndex
        self.index.sync([self.document('a','Červené auto.')]);self.index.search('pernatý tvor')
        other=CaptionIndex(self.index.path,self.index.encoder);other.sync([self.document('a','Bílá labuť.')])
        result=self.index.search('pernatý tvor',mode='semantic')
        self.assertAlmostEqual(result['candidates'][0]['semantic_score'],1)
    def test_bad_vectors_and_wrong_encoder_never_partially_update_index(self):
        from app.photo_library_caption_index import CaptionIndex
        self.index.sync([self.document('old','Původní text.')])
        with patch.object(self.index.encoder,'encode',return_value={'vectors':[[float('nan')]*384],'owners':[0],'truncated':False}):
            with self.assertRaises(ValueError):self.index.sync([self.document('new','Jiný text.')])
        self.assertEqual(self.index.search('text',mode='lexical')['indexed_documents'],1)
        with self.assertRaises(ValueError):CaptionIndex(self.index.path,SimpleNamespace(identity='other-model'))
    def test_query_text_is_not_fts_or_sql_syntax(self):
        self.index.sync([self.document('a','Labuť na vodě.')])
        result=self.index.search('"labuť" OR 1=1; DROP TABLE documents; --',mode='lexical')
        self.assertEqual(result['indexed_documents'],1)
        with self.index.connect() as db:self.assertEqual(db.execute('SELECT count(*) FROM documents').fetchone()[0],1)
    def test_long_description_chunks_preserve_tail_and_mask_padding(self):
        from app.photo_library_caption_index import E5Encoder
        np=self.np;seen=[]
        class Tokenizer:
            def encode(self,text):
                if text.endswith(':'):ids=[0,10,2]
                elif text.endswith(': '):ids=[0,10,6,2]
                else:ids=[0,10]+list(range(100,100+len(text.split(': ',1)[1].split())))+[2]
                return SimpleNamespace(ids=ids)
            def token_to_id(self,token):return 1
        class Session:
            def run(self,unused,feeds):
                seen.extend(feeds['input_ids'][i][feeds['attention_mask'][i].astype(bool)].tolist() for i in range(len(feeds['input_ids'])))
                return [np.ones((*feeds['input_ids'].shape,384),dtype='<f4')]
        encoder=E5Encoder.__new__(E5Encoder);encoder.np=np;encoder.tokenizer=Tokenizer();encoder.session=Session();encoder.inputs={'input_ids','attention_mask'}
        result=encoder.encode([' '.join(['slovo']*1200),'krátký text'],'passage')
        self.assertFalse(result['truncated']);self.assertEqual(set(result['owners']),{0,1})
        self.assertTrue(all(len(row)<=512 for row in seen));self.assertTrue(any(1299 in row for row in seen))
        self.assertTrue(all(abs(np.linalg.norm(row)-1)<1e-5 for row in result['vectors']))


class PhotoTestCleanupTests(unittest.TestCase):
    def setUp(self):
        from app import photo_library_test_cleanup as cleanup
        self.cleanup=cleanup;self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name).resolve();self.state=self.root/'state';self.state.mkdir()
        self.files=[self.root/'fixture-a.txt',self.root/'fixture-b.txt']
        for i,path in enumerate(self.files):path.write_text('synthetic-'+str(i))
        entries=[]
        for path in self.files:
            info=path.stat();entries.append({'path':str(path),'bytes':info.st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                'device':info.st_dev,'inode':info.st_ino,'mtime_ns':info.st_mtime_ns})
        self.plan={'files':entries,'count':len(entries),'bytes':sum(x['bytes'] for x in entries)}
        self.sha=cleanup.digest(self.plan);(self.state/'manifest.json').write_text(json.dumps(self.plan))
        a=patch.object(cleanup,'ROOT',self.state);b=patch.object(cleanup,'EXPECTED_DIGEST',self.sha);a.start();b.start();self.addCleanup(a.stop);self.addCleanup(b.stop)
    def run_cleanup(self):return self.cleanup.apply(manifest_digest=self.sha,confirmation=self.cleanup.CONFIRMATION)
    def test_requires_exact_phrase_and_scope_before_any_unlink(self):
        for digest,phrase in [(self.sha,'ano'),('a'*64,self.cleanup.CONFIRMATION)]:
            with self.assertRaises(ValueError):self.cleanup.apply(manifest_digest=digest,confirmation=phrase)
        self.assertTrue(all(path.exists() for path in self.files))
    def test_changed_later_file_blocks_all_deletions(self):
        self.files[1].write_text('changed')
        with self.assertRaises(ValueError):self.run_cleanup()
        self.assertTrue(all(path.exists() for path in self.files))
    def test_symlink_is_rejected_and_other_files_remain(self):
        original=self.root/'original.txt';original.write_text('keep')
        self.files[1].unlink();self.files[1].symlink_to(original)
        with self.assertRaises(ValueError):self.run_cleanup()
        self.assertTrue(self.files[0].exists());self.assertEqual(original.read_text(),'keep')
    def test_completed_request_does_not_delete_a_new_file_at_old_path(self):
        result=self.run_cleanup();self.assertEqual(result['deleted_count'],2)
        self.assertTrue(result['stop_after_cleanup']);self.assertEqual(result['paid_calls'],0)
        self.files[0].write_text('new unrelated file')
        self.assertEqual(self.run_cleanup(),result);self.assertTrue(self.files[0].exists())
    def test_original_uncertain_unlink_resumes_without_repeating_it(self):
        receipt={'manifest_digest':self.sha,'status':'deleting','deleted':[],'intent':str(self.files[0])}
        (self.state/'receipt.json').write_text(json.dumps(receipt));self.files[0].unlink()
        result=self.run_cleanup();self.assertEqual(result['status'],'done');self.assertEqual(result['deleted_count'],2)


class LocalReviewTests(unittest.TestCase):
    def test_retry_older_set_preserves_ready_rows_and_visits_each_missing_preview_once(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            bridge = FakeBridge(root)
            svc = PhotoLibrary(root/'state',bridge=bridge,background=False,vision_driver=False)
            missing = [dict(bridge.snapshot, asset_id=f'missing-{i}', created=1700000000+i) for i in range(3)]
            current = [missing[0],{**missing[1],'fingerprint':'b'*64},missing[2]]
            bridge.catalog = lambda receipt: current
            bridge.inspection_file = lambda ref: root/'fixture.jpg'
            chosen = str(uuid4())
            original = dict(bridge.snapshot, created=1700000000)
            feature = dict(bits=1234,colors=[100]*48,sharp=50,light=150,ratio=1.5)
            with svc.connect() as db:
                for number in (1,2):
                    ident = str(uuid4())
                    svc._insert_job(db,ident,'review',{'batch':number})
                    db.execute("UPDATE jobs SET status='done',result=? WHERE id=?", (json.dumps({'left':400}),ident))
                latest_id = ident
                db.execute('INSERT INTO photos(id,asset_id,snapshot) VALUES(?,?,?)',
                           (chosen,original['asset_id'],json.dumps(original)))
                db.execute("""INSERT INTO review_items(position,snapshot,state,photo_id,feature,preview,decision)
                              VALUES(0,?,'ready',?,?,?,'keep')""",
                           (json.dumps(original),chosen,json.dumps(feature),b'already-loaded'))
                db.executemany("INSERT INTO review_items(position,snapshot,state) VALUES(?,?,'unavailable')",
                               [(i,json.dumps(snapshot)) for i,snapshot in enumerate(missing,1)])
                db.execute("INSERT INTO review_items(position,snapshot,state) VALUES(400,?,'unavailable')",
                           (json.dumps({**original, 'asset_id':'other-set'}),))
                svc.set_setting(db,'review_catalog_id','original-selection')

            unavailable = True
            def respond(operation, ident, data):
                result = {'status':'catalog_ready'} if operation == 'review_catalog' else {
                    'status':'preview_ready','items':[
                        dict(item, file='fixture', sha256='fixture', unavailable=unavailable and item['asset_id']=='missing-0')
                        for item in data['items']]}
                bridge.responses[ident] = result
                return result
            bridge.respond = respond
            request_id = str(uuid4())
            retry = svc.review.retry(request_id,1)
            self.assertEqual(retry['total'],3)
            self.assertEqual(svc.review.retry(request_id,1)['id'],request_id)
            with self.assertRaises(PhotoError):
                svc.review.retry(request_id,2)
            with self.assertRaises(PhotoError):
                svc.review.retry(str(uuid4()),2)
            self.assertTrue(svc.review.view(1)['retry_active'])
            bridge.defer = True
            svc.drain()
            self.assertEqual(svc.job(request_id)['status'],'running')
            svc = PhotoLibrary(root/'state',bridge=bridge,background=False,vision_driver=False)
            svc.drain()
            self.assertEqual([op for op,_,_ in bridge.calls],['review_catalog'])
            bridge.respond(*bridge.calls[0])
            bridge.defer = False
            with patch('app.photo_library_review.BATCH',2), patch('app.photo_library_review.inspect_image',return_value=(b'new-preview',feature)):
                svc.drain()
                view = svc.review.view(1)
                self.assertEqual(view['retry_job']['status'],'done')
                self.assertEqual((view['retry_job']['processed'],view['batch_progress']['unavailable']),(3,1))
                self.assertEqual(svc.review.view()['batch_progress']['unavailable'],1)
                self.assertEqual(view['job']['id'],latest_id)
                attempted = [item for op,_,data in bridge.calls if op=='preview' for item in data['items']]
                self.assertEqual([(item['asset_id'],item['fingerprint']) for item in attempted],
                                 [(snap['asset_id'],snap['fingerprint']) for snap in current])
                with svc.connect() as db:
                    row=db.execute('SELECT photo_id,preview,decision FROM review_items WHERE position=0').fetchone()
                    self.assertEqual(tuple(row),(chosen,b'already-loaded','keep'))
                    self.assertEqual(svc.setting(db,'review_catalog_id'),'original-selection')
                unavailable = False
                self.assertEqual(svc.review.retry(str(uuid4()),1)['total'],1)
                svc.drain()
                self.assertEqual(svc.review.view(1)['batch_progress']['unavailable'],0)
            self.assertTrue(all(op in {'review_catalog','preview'} for op,_,_ in bridge.calls))

    def test_sample_spans_periods_keeps_days_and_bounds_large_day(self):
        from app.photo_library_review import sample_days
        rows = [dict(created=1600000000+day*86400+i,asset_id=(day,i)) for day in range(160) for i in range(10)]
        chosen = sample_days(rows,'pilot')
        self.assertEqual(len(chosen),400)
        self.assertEqual(len({r['asset_id'] for r in chosen}),400)
        self.assertEqual(set(r['asset_id'][0]//40 for r in chosen),set(range(4)))
        self.assertEqual(len({r['asset_id'][0] for r in chosen}),40)
        self.assertEqual(len(sample_days([dict(created=1600000000+i) for i in range(500)],'pilot')),400)
        self.assertEqual(sample_days([], 'pilot'),[])

    def test_review_from_catalog_to_version_bound_confirmation(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder).resolve()
            bridge=FakeBridge(root)
            svc=PhotoLibrary(root/'state',bridge=bridge,background=False,vision_driver=False)
            snapshots=[dict(bridge.snapshot, asset_id='image-'+str(i), created=1700000000+i, screenshot=i==2,
                            favorite=i==0,live=i==0) for i in range(3)]
            image=root/'fixture.jpg'
            Image.new('RGB',(90,60),'blue').save(image)
            digest=hashlib.sha256(image.read_bytes()).hexdigest()
            bridge.catalog=lambda response:snapshots
            bridge.inspection_file=lambda ref:image
            original=bridge.respond
            def respond(op,ident,data):
                if op=='review_catalog': return {'status':'catalog_ready'}
                if op=='preview':
                    return {'status':'preview_ready','items':[dict(s,file='fixture',sha256=digest) for s in snapshots]}
                if op=='review_verify':
                    return {'status':'resources_checked','items':[dict(asset_id=s['asset_id'],signature='b'*64) for s in data['items']]}
                return original(op,ident,data)
            bridge.respond=respond
            pilot=svc.review.start(str(uuid4()))
            self.assertEqual(svc.review.start(str(uuid4()))['id'],pilot['id'])
            svc.drain()
            view=svc.review.view()
            self.assertEqual(view['job']['processed'],3)
            group,screen=view['groups']
            self.assertEqual((group['kind'],screen['kind']),('copies','screens'))
            self.assertTrue(group['cards'][0]['favorite'])
            ids=[p['id'] for p in group['cards']]
            versions=[p['version'] for p in group['cards']]
            svc.review.verify_originals(str(uuid4()),ids,versions)
            svc.drain()
            self.assertEqual(svc.review.view()['groups'][0]['verification'],'same')
            # One approval may span groups and names only its immutable selection.
            cross_ids = [ids[0],screen['cards'][0]['id']]
            cross_versions = [versions[0],screen['cards'][0]['version']]
            ids,versions=cross_ids,cross_versions
            self.assertGreater(len(svc.review.picture(ids[0],versions[0])),10)
            with self.assertRaises(PhotoError):
                svc.prepare_delete('icloud',ids,review_versions=versions)
            svc.review.decide(ids,versions,'remove')
            reopened=PhotoLibrary(root/'state',bridge=bridge,background=False,vision_driver=False)
            self.assertEqual(reopened.review.view()['groups'][0]['cards'][0]['decision'],'remove')
            with self.assertRaises(PhotoError):
                svc.prepare_delete('icloud',ids,review_versions=['stale'])
            t=svc.prepare_delete('icloud',ids,review_versions=versions)
            svc.review.decide(ids,versions,'keep')
            with self.assertRaises(PhotoError):
                svc.confirm_delete(str(uuid4()),t['approval_id'],BRAKE)
            svc.review.decide(ids,versions,'remove')
            t=svc.prepare_delete('icloud',ids,review_versions=versions)
            self.assertEqual(t['photos'][0]['review_version'],versions[0])
            self.assertFalse(any(op=='delete' for op,_,_ in bridge.calls))
            op_id=str(uuid4())
            svc.confirm_delete(op_id,t['approval_id'],BRAKE)
            with self.assertRaises(PhotoError):
                svc.prepare_delete('icloud',ids,review_versions=versions)
            locked = [c for g in reopened.review.view()['groups'] for c in g['cards'] if c['id'] in ids]
            self.assertEqual([(c['decision'],c['delete_status']) for c in locked],[('remove','queued')]*2)
            with self.assertRaises(PhotoError):
                reopened.review.decide(ids[:1],versions[:1],'keep')
            svc.drain()
            self.assertEqual(svc.job(op_id)['status'],'done')
            self.assertEqual([x['asset_id'] for op,_,d in bridge.calls if op=='delete' for x in d['items']],['image-0','image-2'])
            self.assertNotIn(ids[0],str(svc.review.view()['groups']))

    def test_next_sets_after_legacy_pilot_preserve_decisions_and_exhaust_catalog(self):
        from concurrent.futures import ThreadPoolExecutor

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            bridge = FakeBridge(root)
            svc = PhotoLibrary(root/'state', bridge=bridge, background=False, vision_driver=False)
            catalog = [dict(bridge.snapshot, asset_id=f'item-{i}', created=1700000000+i*86400)
                       for i in range(805)]
            bridge.catalog = lambda receipt: catalog
            bridge.inspection_file = lambda ref: root/'synthetic.jpg'
            fail_next_preview = False

            def respond(operation, ident, data):
                nonlocal fail_next_preview
                if operation == 'review_catalog':
                    result = {'status':'catalog_ready'}
                else:
                    self.assertEqual(operation, 'preview')
                    if fail_next_preview:
                        fail_next_preview = False
                        return {'status':'failed'}
                    result = {'status':'preview_ready', 'items':[
                        dict(item, file='fixture', sha256='fixture', unavailable=i != 0)
                        for i, item in enumerate(data['items'])]}
                bridge.responses[ident] = result
                return result

            bridge.respond = respond
            feature = dict(bits=1234, colors=[100]*48, sharp=50, light=150, ratio=1.5)
            with patch('app.photo_library_review.inspect_image', return_value=(b'fixture',feature)):
                pilot = svc.review.start(str(uuid4()))['id']
                svc.drain()
                view = svc.review.view()
                self.assertEqual((view['job']['processed'],view['left']), (400,405))
                old = view['groups'][0]['cards'][0]
                svc.review.decide([old['id']], [old['version']], 'remove')
                # The deployed pilot predates batch numbers and the catalog pointer.
                with svc.connect() as db:
                    db.execute("UPDATE jobs SET payload='{}',result=json_remove(result,'$.left') WHERE id=?", (pilot,))
                    db.execute("DELETE FROM settings WHERE key='review_catalog_id'")
                with ThreadPoolExecutor(max_workers=2) as pool:
                    jobs = list(pool.map(lambda _:svc.review.start(str(uuid4()), after=pilot)['id'], range(2)))
                second = jobs[0]
                self.assertEqual(second, jobs[1])
                with self.assertRaises(PhotoError):
                    svc.review.start(str(uuid4()), after=second)
                svc.drain()
                view = svc.review.view()
                self.assertEqual((view['batch'],view['job']['processed'],view['left']), (2,400,5))
                self.assertEqual([card['id'] for card in view['marked']], [old['id']])
                self.assertEqual(svc.review.view(1)['marked'][0]['decision'], 'remove')
                third = svc.review.start(str(uuid4()), after=second)['id']
                fail_next_preview = True
                svc.drain()
                self.assertEqual(svc.job(third)['status'], 'failed')
                reopened = PhotoLibrary(root/'state', bridge=bridge, background=False, vision_driver=False)
                resumed = reopened.review.start(str(uuid4()))['id']
                reopened.drain()
                last = reopened.review.view()
                self.assertEqual((last['latest_batch'],last['job']['processed'],last['left']), (3,5,0))
                cards = last['groups'][0]['cards']
                self.assertEqual(last['groups'][0]['kind'], 'copies')
                self.assertIn(3, {c['batch'] for c in cards})
                self.assertIn(1, {c['batch'] for c in cards})
                self.assertEqual(reopened.review.start(third, after=second)['id'], third)
                for parent in (pilot, resumed):
                    with self.assertRaises(PhotoError):
                        reopened.review.start(str(uuid4()), after=parent)
                with self.assertRaises(PhotoError):
                    reopened.review.view(4)
                with reopened.connect() as db:
                    counts = db.execute("SELECT COUNT(*),COUNT(DISTINCT json_extract(snapshot,'$.asset_id')) FROM review_items").fetchone()
                self.assertEqual(tuple(counts), (805,805))
                self.assertEqual([op for op,_,_ in bridge.calls if op != 'preview'], ['review_catalog'])
                self.assertEqual({d['scan_id'] for op,_,d in bridge.calls if op=='preview'}, {pilot})
