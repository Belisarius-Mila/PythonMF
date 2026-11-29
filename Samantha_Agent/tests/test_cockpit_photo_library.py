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
        self.service=PhotoLibrary(Path(self.tmp.name).resolve()/'state',bridge=FakeBridge(Path(self.tmp.name).resolve()/'exports'),background=False)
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
    def pair(self):
        code=self.service.pairing_code();status,headers,_=self.call('/api/photos/pair',{'code':code,'label':'fixture'})
        self.assertEqual(status,200);self.cookie=headers['Set-Cookie'].split(';')[0]
    def test_shell_and_anonymous_state_no_private_details(self):
        status,_,raw=self.call('/photos/');self.assertEqual(status,200);self.assertIn('Fotografie'.encode(),raw)
        status,_,raw=self.call('/api/photos/state');self.assertEqual(json.loads(raw),{'paired':False})
        status,_,_=self.call('/api/photos/jobs/00000000-0000-4000-8000-000000000001');self.assertEqual(status,401)
    def test_pairing_cookie_and_rejected_origins(self):
        code=self.service.pairing_code()
        for origin in [None,'https://evil.invalid','http://'+self.host+'/x','http://'+self.host+'?bad']:
            status,_,_=self.call('/api/photos/pair',{'code':code,'label':'fixture'},Origin=origin);self.assertEqual(status,401)
        status,headers,_=self.call('/api/photos/pair',{'code':code,'label':'fixture'});self.assertEqual(status,200)
        cookie=headers['Set-Cookie'];self.assertIn('HttpOnly',cookie);self.assertIn('SameSite=Strict',cookie);self.assertIn('Path=/api/photos',cookie)
    def test_authenticated_files_and_archive_are_private(self):
        self.pair();token=self.cookie.split('=',1)[1]
        from uuid import uuid4
        ident=str(uuid4());self.service.queue(token,ident,'search',{'query':'fixture','start':'','end':'','offset':0});self.service.drain()
        pid=self.service.job(token,ident)['photos'][0]['id']
        status,headers,raw=self.call('/api/photos/file/'+pid+'/working');self.assertEqual(status,200);self.assertEqual(raw,b'fixture-jpeg');self.assertIn('no-store',headers['Cache-Control'])
        self.cookie='';status,_,raw=self.call('/api/photos/file/'+pid+'/working');self.assertEqual(status,401);self.assertNotIn(b'fixture-jpeg',raw)
    def test_post_requires_owner_and_strict_fields(self):
        status,_,_=self.call('/api/photos/search',{'request_id':'bad','query':'fixture','start':'','end':'','offset':0});self.assertEqual(status,401)
        self.pair();status,_,_=self.call('/api/photos/tray',{'ids':[],'confirmed':True});self.assertEqual(status,400)
        status,_,_=self.call('/api/photos/state?token=secret');self.assertEqual(status,400)
    @unittest.skipUnless(shutil.which('node'),'Node required')
    def test_selection_confirmation_and_sharing_browser_contract(self):
        root=Path(__file__).resolve().parents[1]
        r=subprocess.run(['node',str(root/'tests/test_photo_library_ui.js')],cwd=root,capture_output=True,text=True,timeout=20)
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)
        self.assertIn('photo_ui_contract_passed',r.stdout)
