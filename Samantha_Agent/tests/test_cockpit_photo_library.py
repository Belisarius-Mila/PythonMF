import http.client
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
import unittest
from urllib.parse import urlsplit

from app.cockpit_photo_library import photo_get_route,photo_post_route
from app.photo_library import PhotoLibrary
from tests.test_photo_library import FakeBridge


class PhotoHttpTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.service=PhotoLibrary(Path(self.tmp.name).resolve()/'state',bridge=FakeBridge(Path(self.tmp.name).resolve()/'exports'),background=False,vision_driver=False)
        svc=self.service
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                if not photo_get_route(urlsplit(self.path),self,service=svc): self.send_error(404)
            def do_POST(self):
                if not photo_post_route(urlsplit(self.path),self,service=svc): self.send_error(404)
            def read_json(self): return json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            def log_message(self,*args): pass
        self.server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.addCleanup(self.close)
        self.host=f'127.0.0.1:{self.server.server_port}'
        self.cookie=''
    def close(self): self.server.shutdown();self.server.server_close();self.thread.join()
    def call(self,path,body=None,**extra):
        h={'Origin':'http://'+self.host}
        if self.cookie:h['Cookie']=self.cookie
        h.update(extra)
        if h.get('Origin') is None:h.pop('Origin')
        conn=http.client.HTTPConnection('127.0.0.1',self.server.server_port)
        conn.request('POST' if body is not None else 'GET',path,None if body is None else json.dumps(body),headers=h)
        r=conn.getresponse(); raw=r.read(); headers=dict(r.getheaders());status=r.status;conn.close()
        return status,headers,raw
    def test_review_entry_points_registered_and_guarded(self):
        from app.cockpit import COCKPIT_POST_ACTIONS
        registered={row['path'] for row in COCKPIT_POST_ACTIONS}
        for path in ('review-start','review-retry','review-decision','review-verify','review-delete-prepare','review-delete'):
            route='/api/photos/'+path
            self.assertIn(route,registered)
            self.assertEqual(self.call(route,{})[0],400)
            self.assertEqual(self.call(route,{},Origin='https://other.invalid')[0],401)
        self.assertEqual(json.loads(self.call('/api/photos/review')[2]),{'job':None,'groups':[]})

    def test_review_retry_over_http_accepts_only_an_existing_set_with_missing_previews(self):
        from uuid import uuid4
        route='/api/photos/review-retry'
        ident=str(uuid4())
        self.assertEqual(self.call(route,{'request_id':ident,'batch':1})[0],400)
        first=self.service.review.start(str(uuid4()))['id']
        self.service.update_job(first,status='done')
        with self.service.connect() as db:
            db.execute("INSERT INTO review_items(position,snapshot,state) VALUES(0,'{}','unavailable')")
        for value in (True, '1', 0, 2):
            self.assertEqual(self.call(route,{'request_id':ident,'batch':value})[0],400)
        status, _, raw=self.call(route,{'request_id':ident,'batch':1})
        self.assertEqual(status,200)
        self.assertEqual(json.loads(raw)['total'],1)
        view=json.loads(self.call('/api/photos/review/1')[2])
        self.assertEqual(view['job']['id'],first)
        self.assertEqual(view['retry_job']['id'],ident)
        self.assertEqual(view['batch_progress']['unavailable'],1)

    def test_next_review_over_http_returns_one_set_and_keeps_pilot_accessible(self):
        from uuid import uuid4
        route = '/api/photos/review-start'
        first, second = str(uuid4()), str(uuid4())
        self.assertEqual(self.call(route, {'request_id':first})[0], 200)
        self.service.update_job(first, status='done')
        for invalid in (None, '', 1):
            self.assertEqual(self.call(route, {'request_id':second,'after':invalid})[0], 400)
        for ident in (second, str(uuid4())):
            status, _, raw = self.call(route, {'request_id':ident,'after':first})
            self.assertEqual(status, 200)
            self.assertEqual(json.loads(raw)['id'], second)
        for path, number in [('review',2), ('review/1',1), ('review/2',2)]:
            status, _, raw = self.call('/api/photos/'+path)
            self.assertEqual(status, 200)
            self.assertEqual(json.loads(raw)['batch'], number)
        self.assertEqual(self.call('/api/photos/review/3')[0], 400)

    def test_returned_review_selection_requires_a_fresh_click_on_exact_versions(self):
        from uuid import uuid4
        from app.photo_library import BRAKE
        svc=self.service
        bridge=svc.bridge
        ids=[str(uuid4()),str(uuid4())]
        version='a'*64
        pilot=svc.review.start(str(uuid4()))['id']
        svc.update_job(pilot,status='done')
        with svc.connect() as db:
            for position,pid in enumerate(ids):
                snap=json.dumps(dict(bridge.snapshot,asset_id=pid,created=1700000000+position))
                feature=json.dumps(dict(bits=1,colors=[55]*48,sharp=20,light=100,ratio=1.5))
                db.execute('INSERT INTO photos(id,asset_id,snapshot) VALUES(?,?,?)',(pid,pid,snap))
                db.execute("""INSERT INTO review_items(position,snapshot,state,photo_id,feature,decision)
                           VALUES(?,?,'ready',?,?,'remove')""",(position,snap,pid,feature))
        def action(name,body):
            status,_,raw=self.call('/api/photos/'+name,body)
            self.assertEqual(status,200,raw)
            return json.loads(raw)
        selected={'ids':ids[:1],'versions':[version]}
        ticket=action('review-delete-prepare',selected)
        source=str(uuid4())
        action('delete-confirm',dict(request_id=source,approval_id=ticket['approval_id'],confirmation=BRAKE))
        svc.update_job(source,status='uncertain',launched=1)
        bridge.close_unstarted_delete=lambda ident,request:ident==source
        self.assertEqual(action('verify',{'source_request_id':source})['status'],'not_started')
        marked=json.loads(self.call('/api/photos/review')[2])['marked']
        self.assertEqual({card['id'] for card in marked if card['returned']},set(ids[:1]))
        svc.drain()
        self.assertEqual(bridge.calls,[])
        fresh=action('review-delete-prepare',selected)
        self.assertNotEqual(ticket['approval_id'],fresh['approval_id'])
        self.assertEqual([card['id'] for card in fresh['photos']],ids[:1])
        click={'review_ids':ids[:1],'review_versions':[version]}
        body=dict(request_id=str(uuid4()),approval_id=fresh['approval_id'],**selected)
        route='/api/photos/review-delete'
        self.assertEqual(self.call(route,body,Origin='https://other.invalid')[0],401)
        for invalid in [dict(ids=ids[1:]),dict(versions=['b'*64]),dict(versions=None),
                        dict(extra=True),dict(ids=ids),dict(confirmation=BRAKE)]:
            self.assertEqual(self.call(route,dict(body,**invalid))[0],400)
        generic=dict(request_id=body['request_id'],approval_id=body['approval_id'],confirmation=click)
        self.assertEqual(self.call('/api/photos/delete-confirm',generic)[0],400)
        svc.review.decide(ids[:1],[version],'keep')
        self.assertEqual(self.call(route,body)[0],400)
        self.assertEqual(self.call('/api/photos/review-delete-prepare',selected)[0],400)
        svc.review.decide(ids[:1],[version],'remove')
        self.assertEqual(bridge.calls,[])
        other=action('review-delete-prepare',selected)
        queued=action('review-delete',body)
        self.assertEqual(queued['status'],'queued')
        self.assertEqual(action('review-delete',body)['id'],queued['id'])
        for approval in (fresh,other):
            self.assertEqual(self.call(route,dict(body,request_id=str(uuid4()),approval_id=approval['approval_id']))[0],400)
        svc.drain()
        self.assertEqual(action('review-delete',body)['status'],'done')
        self.assertEqual(bridge.calls[0][2]['confirmation'],click)
        self.assertEqual([(op,[v['asset_id'] for v in data['items']]) for op,_,data in bridge.calls],[('delete',ids[:1])])

    def test_cockpit_access_needs_no_photo_pairing(self):
        status,_,raw=self.call('/photos/');self.assertEqual(status,200);self.assertIn('Fotografie'.encode(),raw)
        self.assertNotIn(b'pairPanel',raw);self.assertNotIn(b'pairForm',raw)
        status,headers,raw=self.call('/api/photos/state');self.assertEqual(status,200)
        self.assertEqual(json.loads(raw)['tray'],[]);self.assertNotIn('Set-Cookie',headers)
        for removed in ['pair','pair-code','disconnect']:
            status,_,_=self.call('/api/photos/'+removed,{})
            self.assertEqual(status,400)
    def test_rejected_origins_without_extra_authentication(self):
        body={'request_id':'00000000-0000-4000-8000-000000000001','query':'fixture','start':'','end':'','offset':0}
        for origin in [None,'https://evil.invalid','http://'+self.host+'/x','http://'+self.host+'?bad']:
            status,_,_=self.call('/api/photos/search',body,Origin=origin);self.assertEqual(status,401)
        status,headers,_=self.call('/api/photos/search',body);self.assertEqual(status,200)
        self.assertNotIn('Set-Cookie',headers)
    def test_files_and_archive_use_cockpit_access_and_remain_no_store(self):
        from uuid import uuid4
        ident=str(uuid4());self.service.queue(ident,'search',{'query':'fixture','start':'','end':'','offset':0});self.service.drain()
        pid=self.service.job(ident)['photos'][0]['id']
        status,headers,raw=self.call('/api/photos/file/'+pid+'/working');self.assertEqual(status,200);self.assertEqual(raw,b'fixture-jpeg');self.assertIn('no-store',headers['Cache-Control'])
        status,headers,raw=self.call('/api/photos/archive',{'ids':[pid],'variant':'working'})
        self.assertEqual(status,200);self.assertEqual(headers['Content-Type'],'application/zip')
    def test_strict_fields_and_delete_confirmation_still_required(self):
        status,_,_=self.call('/api/photos/tray',{'ids':[],'confirmed':True});self.assertEqual(status,400)
        status,_,_=self.call('/api/photos/state?token=secret');self.assertEqual(status,400)
        from uuid import uuid4
        ident=str(uuid4());self.service.queue(ident,'search',{'query':'fixture','start':'','end':'','offset':0});self.service.drain()
        pid=self.service.job(ident)['photos'][0]['id']
        status,_,raw=self.call('/api/photos/delete-prepare',{'kind':'icloud','ids':[pid]});self.assertEqual(status,200)
        ticket=json.loads(raw)
        status,_,_=self.call('/api/photos/delete-confirm',{'request_id':str(uuid4()),'approval_id':ticket['approval_id'],'confirmation':'ano'})
        self.assertEqual(status,400);self.assertFalse(any(x[0]=='delete' for x in self.service.bridge.calls))
        for kind in ('icloud','copies'):
            ticket=self.service.prepare_delete(kind,[pid])
            body={'request_id':str(uuid4()),'approval_id':ticket['approval_id'],
                  'ids':[pid],'versions':[self.service.bridge.snapshot['fingerprint']]}
            self.assertEqual(self.call('/api/photos/review-delete',body)[0],400)
        self.assertFalse(any(x[0]=='delete' for x in self.service.bridge.calls))
    def test_whole_leap_month_uses_exclusive_next_month_native_boundary(self):
        from uuid import uuid4
        status,_,_=self.call('/api/photos/search',{'request_id':str(uuid4()),'query':'fixture','start':'2000-01-01','end':'2024-02-29','offset':0})
        self.assertEqual(status,200);self.service.drain()
        request=self.service.bridge.calls[0][2]
        self.assertEqual(request['start'],'2000-01-01T00:00:00+01:00')
        self.assertEqual(request['end'],'2024-03-01T00:00:00+01:00')

    def test_terra_full_period_http_quote_start_and_restore_without_cookie(self):
        from uuid import uuid4
        from tests.test_photo_library import VisionFakeBridge,VisionFakeDriver
        from app.photo_library_vision import VisionScan
        self.service.bridge=VisionFakeBridge(Path(self.tmp.name).resolve()/'vision-native',12)
        self.service.vision=VisionScan(self.service,VisionFakeDriver())
        ident=str(uuid4());body={'request_id':ident,'query':'bílý pták','start':'2000-01-01','end':'2026-11-30','offset':0}
        status,_,_=self.call('/api/photos/search',body);self.assertEqual(status,200)
        self.service.drain();status,_,raw=self.call('/api/photos/jobs/'+ident);job=json.loads(raw)
        self.assertEqual(job['status'],'awaiting_start');self.assertEqual(job['total'],12)
        status,_,_=self.call('/api/photos/search-control',{'request_id':ident,'action':'start','quote':'wrong'});self.assertEqual(status,400)
        status,_,_=self.call('/api/photos/search-control',{'request_id':ident,'action':'start','quote':job['quote']});self.assertEqual(status,200)
        self.service.drain();status,_,raw=self.call('/api/photos/jobs/'+ident);done=json.loads(raw)
        self.assertEqual(done['status'],'done');self.assertEqual(done['processed'],12);self.assertEqual(len(done['photos']),12)
        self.assertNotIn(b'asset_id',raw)
        status,_,raw=self.call('/api/photos/state');self.assertEqual(json.loads(raw)['latest_search']['id'],ident)

    def test_library_entry_is_a_button(self):
        from app.cockpit_frontend import load_frontend_page
        page=load_frontend_page('cockpit')
        self.assertIn('<button class="secondary library-tab" id="photoLibraryBtn" type="button">Fotografie</button>',page)
        self.assertIn('document.getElementById("photoLibraryBtn").addEventListener("click", () => window.location.assign("/photos/"))',page)
    @unittest.skipUnless(shutil.which('node'),'Node required')
    def test_selection_confirmation_and_sharing_browser_contract(self):
        root=Path(__file__).resolve().parents[1]
        r=subprocess.run(['node',str(root/'tests/test_photo_library_ui.js')],cwd=root,capture_output=True,text=True,timeout=20)
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)
        self.assertIn('photo_ui_contract_passed',r.stdout)
