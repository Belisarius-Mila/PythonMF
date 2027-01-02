"""Photos workspace sharing Cockpit access; durable jobs never repeat uncertain mutations."""
from __future__ import annotations

from contextlib import contextmanager
from datetime import date, datetime, timedelta, time as datetime_time
from zoneinfo import ZoneInfo
import hashlib
import io
import json
from pathlib import Path
import shutil
import sqlite3
import threading
import time
from uuid import UUID, uuid4, uuid5, NAMESPACE_URL
import zipfile

from app.file_persistence import exclusive_file_lock, FileLockTimeoutError
from app.photo_library_native import NativePhotoBridge, NativePhotoError, request_id

ROOT = Path.home()/'Library/Application Support/SamanthaPhotoLibrary/state'
BRAKE = 'Potvrzuji globální brzdu: rozumím riziku a chci pokračovat.'
QUOTA = 500*1024*1024


class PhotoError(ValueError):
    pass


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


class PhotoLibrary:
    def __init__(self, root=ROOT, *, bridge=None, clock=time.time, disk=shutil.disk_usage, background=True, vision_driver=None):
        self.root = Path(root).absolute()
        if self.root != self.root.resolve(): raise PhotoError('Neplatné úložiště.')
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.db = self.root/'photos.sqlite3'
        if self.db.is_symlink(): raise PhotoError('Neplatné úložiště.')
        self.bridge = bridge or NativePhotoBridge()
        self.clock, self.disk, self.background = clock, disk, background
        self.lock = threading.Lock()
        self.thread_lock = threading.Lock()
        self.worker = None
        with self.connect() as db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS photos(id TEXT PRIMARY KEY,asset_id TEXT UNIQUE NOT NULL,snapshot TEXT NOT NULL,
                    working TEXT,thumb TEXT,original TEXT,tray INTEGER NOT NULL DEFAULT 0,source_deleted INTEGER NOT NULL DEFAULT 0);
                CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,kind TEXT NOT NULL,payload TEXT NOT NULL,status TEXT NOT NULL,
                    phase TEXT NOT NULL,native_id TEXT NOT NULL,launched INTEGER NOT NULL DEFAULT 0,result TEXT NOT NULL DEFAULT '{}',
                    message TEXT NOT NULL DEFAULT '',created REAL NOT NULL);
                CREATE TABLE IF NOT EXISTS approvals(id TEXT PRIMARY KEY,kind TEXT NOT NULL,selection TEXT NOT NULL,expires REAL NOT NULL,used_job TEXT);
            ''')
        self.db.chmod(0o600)
        from app.photo_library_review import PhotoReview
        self.review = PhotoReview(self)
        from app.photo_library_vision import VisionScan
        self.vision=VisionScan(self,vision_driver) if vision_driver is not False else None

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.db, timeout=20)
        db.row_factory = sqlite3.Row
        try:
            with db: yield db
        finally: db.close()

    def setting(self, db, key, default=None):
        r = db.execute('SELECT value FROM settings WHERE key=?',(key,)).fetchone()
        return json.loads(r[0]) if r else default

    def set_setting(self, db, key, value):
        db.execute('INSERT OR REPLACE INTO settings VALUES(?,?)',(key,encode(value)))

    def selection(self, db, ids):
        if not isinstance(ids,list) or not 1<=len(ids)<=20 or any(not isinstance(x,str) for x in ids) or len(set(ids))!=len(ids):
            raise PhotoError('Vyber jednu až dvacet fotografií.')
        rows=[]
        for ident in ids:
            request_id(ident)
            r=db.execute('SELECT * FROM photos WHERE id=?',(ident,)).fetchone()
            if not r: raise PhotoError('Výběr už není dostupný. Obnov přehled.')
            rows.append(dict(r))
        return rows

    def card(self, row):
        s=json.loads(row['snapshot'])
        return {'id':row['id'],'created_at':s.get('created_at',''),'width':s.get('width',0),'height':s.get('height',0),
                'ready':bool(row['working'] and row['thumb']),'original_ready':bool(row['original']),
                'can_delete':bool(s.get('can_delete') and not row['source_deleted']), 'source_deleted':bool(row['source_deleted'])}

    def state(self):
        self.kick()
        with self.connect() as db:
            tray=[self.card(r) for r in db.execute('SELECT * FROM photos WHERE tray=1 ORDER BY rowid DESC LIMIT 200')]
            jobs=[self.public_job(r) for r in db.execute("SELECT * FROM jobs ORDER BY CASE WHEN status='running' THEN 0 WHEN status='queued' THEN 1 WHEN status='uncertain' THEN 2 WHEN status IN ('awaiting_start','paused') THEN 3 ELSE 4 END,created DESC LIMIT 10")]
            authorization=self.setting(db,'authorization','unknown')
            row=db.execute("SELECT * FROM jobs WHERE kind='search' ORDER BY created DESC,rowid DESC LIMIT 1").fetchone()
            latest=None
            if row:
                payload=json.loads(row['payload'])
                latest={**self.public_job(row),'query':{k:payload[k] for k in ('query','start','end','offset')}}
        return {'tray':tray,'jobs':jobs,'authorization':authorization,'brake':BRAKE,'max_selection':20,'latest_search':latest}

    def public_job(self,r):
        value={'id':r['id'],'kind':r['kind'],'status':r['status'],'message':r['message']}
        result=json.loads(r['result'])
        if r['kind']=='search':
            value['query_label']=json.loads(r['payload']).get('query','')
            value['engine']='terra' if r['phase'].startswith('vision_') else 'apple_legacy'
        for k in ('ids','has_more','next_offset','truncated','deleted_count','total','processed','cached','unavailable','remaining','quote','estimated_credits','spent_credits','usage_unknown','catalog_at'):
            if k in result: value[k]=result[k]
        return value

    def job(self, ident):
        request_id(ident); self.kick()
        with self.connect() as db:
            r=db.execute('SELECT * FROM jobs WHERE id=?',(ident,)).fetchone()
            if not r: raise PhotoError('Operace neexistuje.')
            result=self.public_job(r)
            result['photos']=[self.card(p) for x in result.get('ids',[]) if (p:=db.execute('SELECT * FROM photos WHERE id=?',(x,)).fetchone())]
            reasons=json.loads(r['result']).get('reasons',[])
            for i,photo in enumerate(result['photos']):
                if i<len(reasons):photo['reason']=reasons[i]
        return result

    def _insert_job(self,db,ident,kind,payload):
        request_id(ident)
        old=db.execute('SELECT * FROM jobs WHERE id=?',(ident,)).fetchone()
        if old:
            if old['kind']!=kind or json.loads(old['payload']).get('_request',json.loads(old['payload']))!=payload: raise PhotoError('Toto ID patří jinému původnímu požadavku.')
            return self.public_job(old)
        pending=db.execute("SELECT count(*) FROM jobs WHERE status IN ('queued','running')").fetchone()[0]
        if pending>=10: raise PhotoError('Nejdřív nech doběhnout předchozí operace.')
        db.execute('INSERT INTO jobs(id,kind,payload,status,phase,native_id,created) VALUES(?,?,?,?,?,?,?)',
                   (ident,kind,encode({**payload,'_request':payload}),'queued',kind,ident,self.clock()))
        return {'id':ident,'kind':kind,'status':'queued'}

    def queue(self,ident,kind,data):
        if not isinstance(data,dict): raise PhotoError('Neplatný požadavek.')
        if kind=='search':
            if set(data)!={'query','start','end','offset'}: raise PhotoError('Neplatné hledání.')
            q=data['query']
            if not isinstance(q,str) or len(q)>200 or any(ord(c)<32 for c in q): raise PhotoError('Dotaz může mít nejvýše 200 znaků.')
            for key in ('start','end'):
                value=data[key]
                if not isinstance(value,str): raise PhotoError('Neplatné datum.')
                if value:
                    try: date.fromisoformat(value)
                    except ValueError: raise PhotoError('Neplatné datum.') from None
            if data['start'] and data['end'] and data['start']>data['end']: raise PhotoError('Začátek intervalu je za koncem.')
            if type(data['offset']) is not int or not 0<=data['offset']<=1980: raise PhotoError('Neplatná stránka.')
        elif kind=='authorize':
            if data: raise PhotoError('Neplatná autorizace.')
        elif kind=='original':
            if set(data)!={'ids'}: raise PhotoError('Neplatný výběr.')
            with self.connect() as db:
                rows=self.selection(db,data['ids'])
                if any(r['source_deleted'] for r in rows): raise PhotoError('Originál byl odebraný z knihovny.')
                data={'items':self.snapshots(rows),'ids':data['ids']}
        else: raise PhotoError('Nepovolená operace.')
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            exists=db.execute('SELECT 1 FROM jobs WHERE id=?',(ident,)).fetchone()
            if kind=='search' and self.vision and not exists:
                if not data['query'].strip():raise PhotoError('Zadej, co má Terra na fotografiích hledat.')
                if data['offset']!=0:raise PhotoError('Terra vrací nejvýše 50 výsledků z celého období.')
                if not data['start'] or not data['end']:raise PhotoError('Vyber celé časové období.')
                try:self.vision.initialize(db,ident)
                except Exception as exc:raise PhotoError('Terra zatím není aktivovaná nebo nemá ověřený obrazový přístup.') from exc
            result=self._insert_job(db,ident,kind,data)
            if kind=='search' and self.vision and not exists:
                db.execute("UPDATE jobs SET phase='vision_catalog',native_id=? WHERE id=?",(str(uuid5(UUID(ident),'catalog')),ident))
        self.kick(); return result

    def snapshots(self,rows):
        return [{k:json.loads(r['snapshot'])[k] for k in ('asset_id','fingerprint','cloud_id')} for r in rows]

    def tray(self,ids):
        with self.connect() as db:
            rows=self.selection(db,ids)
            if any(not r['working'] for r in rows): raise PhotoError('Nejdřív počkej na přípravu kopií.')
            count=db.execute('SELECT count(*) FROM photos WHERE tray=1').fetchone()[0]
            if count+sum(not r['tray'] for r in rows)>200: raise PhotoError('Schránka má nejvýše 200 fotografií.')
            db.executemany('UPDATE photos SET tray=1 WHERE id=?',[(r['id'],) for r in rows])
        return {'ok':True}

    def file_stamps(self,row):
        stamps={}
        for key in ('working','thumb','original'):
            if row[key]:
                stat=self.bridge.file(row[key]).stat()
                stamps[key]=[stat.st_ino,stat.st_size,stat.st_mtime_ns]
        return stamps

    def prepare_delete(self,kind,ids, *, review_versions=None):
        if kind not in {'copies','icloud'}: raise PhotoError('Neplatný druh mazání.')
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            rows = (self.review.check(db,ids,review_versions,marked=True) if review_versions is not None
                    else self.selection(db,ids))
            if kind=='icloud' and review_versions is None and set(ids).intersection(self.review.pending_deletions(db)):
                raise PhotoError('U části výběru už probíhá mazání nebo ověření výsledku.')
            if kind=='icloud' and any(not self.card(r)['can_delete'] for r in rows):
                raise PhotoError('Některý originál nelze bezpečně ztotožnit nebo smazat.')
            if kind=='copies' and any(not any(r[k] for k in ('working','thumb','original')) for r in rows):
                raise PhotoError('Některá pracovní kopie už neexistuje.')
            if kind=='copies':
                rows=[{**r,'_files':self.file_stamps(r)} for r in rows]
            if review_versions is not None:
                rows = [{**r,'_review_version':v} for r,v in zip(rows,review_versions)]
            ident=str(uuid4())
            db.execute('INSERT INTO approvals VALUES(?,?,?,?,NULL)',(ident,kind,encode(rows),self.clock()+300))
        photos = [self.card(r) for r in rows]
        if review_versions is not None:
            for card, version in zip(photos, review_versions):
                card['review_version'] = version
        return {'approval_id':ident,'kind':kind,'photos':photos,'brake':BRAKE,'expires_in':300}

    def confirm_delete(self,ident,approval,phrase):
        if phrase!=BRAKE: raise PhotoError('Přepiš přesnou potvrzovací větu.')
        return self._commit_delete(ident,approval,phrase)

    def delete_marked(self,ident,approval,ids,versions):
        """One explicit Cockpit click on the visible review selection."""
        return self._commit_delete(ident,approval,{'review_ids':ids,'review_versions':versions})

    def _commit_delete(self,ident,approval,confirmation):
        request_id(ident); request_id(approval)
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            ticket=db.execute('SELECT * FROM approvals WHERE id=?',(approval,)).fetchone()
            if not ticket: raise PhotoError('Potvrzení neexistuje.')
            rows=json.loads(ticket['selection']); ids=[r['id'] for r in rows]
            if confirmation != BRAKE:
                if (ticket['kind'] != 'icloud' or not all('_review_version' in r for r in rows)
                        or confirmation != {'review_ids':ids,'review_versions':[r['_review_version'] for r in rows]}):
                    raise PhotoError('Označené snímky nesouhlasí s výběrem. Obnov přehled.')
            data={'ids':ids,'items':self.snapshots(rows),'approval_id':approval,'confirmation':confirmation,'rows':rows}
            kind='delete_copies' if ticket['kind']=='copies' else 'delete'
            if ticket['used_job']:
                if ticket['used_job']!=ident: raise PhotoError('Tento výběr už má původní operaci. Ověř její stav.')
                return self._insert_job(db,ident,kind,data)
            if ticket['expires']<self.clock(): raise PhotoError('Potvrzení vypršelo. Zkontroluj výběr znovu.')
            current=self.selection(db,ids)
            if kind=='delete' and '_review_version' not in rows[0] and set(ids).intersection(self.review.pending_deletions(db)):
                raise PhotoError('U části výběru už probíhá mazání nebo ověření výsledku.')
            if '_review_version' in rows[0]:
                versions = [r['_review_version'] for r in rows]
                current = self.review.check(db,ids,versions,marked=True)
                current = [{**r,'_review_version':v} for r,v in zip(current,versions)]
            if kind=='delete_copies': current=[{**r,'_files':self.file_stamps(r)} for r in current]
            if encode(current)!=encode(rows): raise PhotoError('Výběr se změnil. Zkontroluj jej znovu.')
            result=self._insert_job(db,ident,kind,data)
            db.execute('UPDATE approvals SET used_job=? WHERE id=?',(ident,approval))
        self.kick(); return result

    def verify(self,source):
        request_id(source)
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            row=db.execute('SELECT * FROM jobs WHERE id=?',(source,)).fetchone()
            if not row or row['kind'] not in {'delete','delete_copies'} or row['status']!='uncertain': raise PhotoError('Tato operace nečeká na ověření.')
            if row['kind']=='delete_copies':
                data=json.loads(row['payload'])
                paths=[self.bridge.file(r[k]) for r in data['rows'] for k in ('working','thumb','original') if r[k]]
                if any(p.exists() for p in paths): raise PhotoError('Část kopií stále existuje. Přerušený úklid vyžaduje ruční kontrolu; žádný soubor se nyní nemaže.')
                db.executemany('UPDATE photos SET working=NULL,thumb=NULL,original=NULL,tray=0 WHERE id=?',[(x,) for x in data['ids']])
                db.execute("UPDATE jobs SET status='done',message='' WHERE id=?",(source,))
                return {'id':source,'kind':'delete_copies','status':'done'}
            data=json.loads(row['payload'])
            request={k:data[k] for k in ('items','approval_id','confirmation')}
            if self.bridge.close_unstarted_delete(row['native_id'],request):
                db.execute("UPDATE jobs SET status='not_started',message=? WHERE id=?",
                           ('Původní mazání se nespustilo. Výběr je vrácený k potvrzení.',source))
                return {'id':source,'kind':'delete','status':'not_started'}
            previous=db.execute("SELECT * FROM jobs WHERE kind='verify_delete' AND instr(payload,?)>0 ORDER BY rowid DESC",
                ('"source_request_id":"'+source+'"',)).fetchall()
            if previous and previous[0]['status'] in {'queued','running'}: return self.public_job(previous[0])
            ident=str(uuid5(NAMESPACE_URL,'samantha-photo-verify:'+source+':'+str(len(previous))))
            data={'source_request_id':source,'ids':json.loads(row['payload'])['ids']}
            value=self._insert_job(db,ident,'verify_delete',data)
        self.kick(); return value

    def file(self,ident,variant):
        if variant not in {'working','thumb','original'}: raise PhotoError('Neplatný druh souboru.')
        with self.connect() as db: r=self.selection(db,[ident])[0]
        if not r[variant]: raise PhotoError('Soubor ještě není připravený.')
        path=self.bridge.file(r[variant])
        if not path.is_file() or path.stat().st_size>128*1024*1024: raise PhotoError('Soubor není dostupný.')
        return path

    def archive(self,ids,variant='working'):
        if variant not in {'working','original'}: raise PhotoError('Neplatný druh souboru.')
        with self.connect() as db: self.selection(db,ids)
        stream=io.BytesIO(); total=0
        with zipfile.ZipFile(stream,'w',zipfile.ZIP_STORED) as out:
            for i,ident in enumerate(ids):
                path=self.file(ident,variant); total+=path.stat().st_size
                if total>128*1024*1024: raise PhotoError('Stahuj nejvýše 128 MiB najednou; zmenši výběr.')
                out.write(path,f'fotografie-{i+1:02}{path.suffix}')
        return stream.getvalue()

    def kick(self):
        if not self.background: return
        with self.thread_lock:
            if self.worker and self.worker.is_alive(): return
            self.worker=threading.Thread(target=self.drain,daemon=True,name='samantha-photos')
            self.worker.start()

    def drain(self):
        if not self.lock.acquire(blocking=False): return
        try:
            with exclusive_file_lock(self.root/'worker',timeout=0): self._drain()
        except FileLockTimeoutError: pass
        finally: self.lock.release()

    def _drain(self):
        # Read late original receipts; never resubmit an uncertain native request.
        with self.connect() as db:
            late=db.execute("SELECT * FROM jobs WHERE status='uncertain' AND launched=1 AND kind!='delete_copies' ORDER BY created DESC LIMIT 50").fetchall()
        for row in late:
            try: value=self.bridge.result(row['native_id'])
            except Exception: continue
            if value and value.get('status') in {'read_verified','catalog_ready','preview_ready','resources_checked','export_finished','authorization_finished','deleted_verified'}:
                self.step(dict(row))
        while True:
            with self.connect() as db:
                row=db.execute("""SELECT * FROM jobs WHERE status IN ('queued','running') ORDER BY launched DESC,
                               CASE WHEN kind IN ('review','review_retry') THEN 2 WHEN phase LIKE 'vision_%' THEN 1 ELSE 0 END,
                               created,rowid LIMIT 1""").fetchone()
            if not row: return
            if not self.step(dict(row)):
                if not self.background: return
                time.sleep(.5)

    def update_job(self,ident,**values):
        with self.connect() as db:
            db.execute('UPDATE jobs SET '+','.join(k+'=?' for k in values)+' WHERE id=?',(*values.values(),ident))

    def step(self,row):
        data=json.loads(row['payload']); op=row['phase']; ident=row['id']
        if op.startswith('vision_'):return self.vision.step(row)
        try:
            if op == 'review_verify':
                return self.review.check_resources(row)
            if op.startswith('review_'):
                return self.review.advance(row)
            if op=='delete_copies':
                if row['launched']:
                    self.update_job(ident,status='uncertain',message='Přerušený úklid kopií vyžaduje kontrolu; originály se neměnily.'); return True
                # Persist intent before the first unlink. Never relaunch an interrupted deletion.
                self.update_job(ident,status='running',launched=1)
                paths=[]
                for r in data['rows']:
                    if self.file_stamps(r)!=r['_files']: raise PhotoError('Pracovní soubory se změnily.')
                    for k in ('working','thumb','original'):
                        if r[k]: paths.append(self.bridge.file(r[k]))
                if len(paths)!=len(set(paths)): raise PhotoError('Sdílené cesty nelze smazat.')
                for p in paths:
                    if not p.is_file(): raise PhotoError('Výběr kopií se změnil.')
                for p in paths: p.unlink()
                with self.connect() as db:
                    db.executemany('UPDATE photos SET working=NULL,thumb=NULL,original=NULL,tray=0 WHERE id=?',[(x,) for x in data['ids']])
                self.update_job(ident,status='done',result=encode({'ids':data['ids'],'deleted_count':len(data['ids'])})); return True
            request={}
            if op=='search':
                request={k:data[k] for k in ('query','start','end','offset')}; request['limit']=20
                for key in ('start','end'):
                    if request[key]:
                        day=date.fromisoformat(request[key])+(timedelta(days=1) if key=='end' else timedelta())
                        request[key]=datetime.combine(day,datetime_time(),ZoneInfo('Europe/Prague')).isoformat()
            elif op in {'working','original'}:
                budget=QUOTA-self.bridge.cached_bytes()
                if budget<2*1024*1024 or self.disk(self.root).free<3*1024**3: raise PhotoError('Úložiště je plné. Uvolni místo nebo potvrď úklid kopií.')
                request={'items':data['items'],'variant':op,'byte_budget':budget}
            elif op=='delete': request={k:data[k] for k in ('items','approval_id','confirmation')}
            elif op=='verify_delete': request={'source_request_id':data['source_request_id']}
            native_op='export' if op in {'working','original'} else op
            if not row['launched']:
                data['launched_at']=self.clock()
                self.update_job(ident,status='running',launched=1,payload=encode(data))
                result=self.bridge.submit(native_op,row['native_id'],request)
            else: result=self.bridge.result(row['native_id'])
            if result is None:
                if self.clock()-data.get('launched_at',row['created'])>300:
                    self.update_job(ident,status='uncertain',message='Výsledek zatím nelze potvrdit. Operace se neopakuje.'); return True
                return False
            if 'authorization' in result:
                with self.connect() as db: self.set_setting(db,'authorization',result['authorization'])
            status=result.get('status')
            if status in {'authorization_required','failed'}:
                self.update_job(ident,status='failed',message='Fotky operaci nepovolily nebo nedokončily. Zkontroluj přístup a otevřenou aplikaci Fotky.'); return True
            if op in {'delete','verify_delete'}:
                if status!='deleted_verified' or result.get('deleted_count')!=len(data['ids']):
                    self.update_job(ident,status='uncertain',message='Smazání není potvrzené. Zkontroluj Fotky; nic se samo neopakuje.')
                    if op=='delete' and status=='delete_unknown' and result.get('attempted') is True:
                        self.verify(ident)
                    return True
                with self.connect() as db:
                    db.executemany('UPDATE photos SET source_deleted=1 WHERE id=?',[(x,) for x in data['ids']])
                    if op=='verify_delete': db.execute("UPDATE jobs SET status='done',message='' WHERE id=?",(data['source_request_id'],))
                    db.execute("UPDATE jobs SET status='done',message='',result=? WHERE id=?",
                               (encode({'ids':data['ids'],'deleted_count':len(data['ids'])}),ident))
                return True
            if op=='search':
                if status!='read_verified': raise PhotoError('Neočekávaný výsledek hledání.')
                found=result.get('items',[])
                if not isinstance(found,list) or len(found)>20: raise PhotoError('Neplatný počet výsledků.')
                ids=[]; needed=[]
                with self.connect() as db:
                    for snap in found:
                        if not isinstance(snap,dict) or not all(isinstance(snap.get(k),str) for k in ('asset_id','fingerprint','cloud_id')):
                            raise PhotoError('Neplatná identita výsledku.')
                        old=db.execute('SELECT * FROM photos WHERE asset_id=?',(snap['asset_id'],)).fetchone()
                        pid=old['id'] if old else str(uuid4()); ids.append(pid)
                        if not old:
                            db.execute('INSERT INTO photos(id,asset_id,snapshot) VALUES(?,?,?)',(pid,snap['asset_id'],encode(snap)))
                            needed.append(snap)
                        elif json.loads(old['snapshot'])['fingerprint']!=snap['fingerprint']:
                            # Preserve old files; changed versions become separate export paths, no implicit file deletion.
                            db.execute('UPDATE photos SET snapshot=?,working=NULL,thumb=NULL,original=NULL,source_deleted=0 WHERE id=?',(encode(snap),pid))
                            needed.append(snap)
                        else:
                            db.execute('UPDATE photos SET snapshot=? WHERE id=?',(encode(snap),pid))
                            if not old['working'] or not old['thumb']: needed.append(snap)
                public={k:result[k] for k in ('has_more','next_offset','truncated') if k in result}; public['ids']=ids
                if needed:
                    payload={**data,'items':[{k:s[k] for k in ('asset_id','fingerprint','cloud_id')} for s in needed]}
                    self.update_job(ident,status='queued',payload=encode(payload),phase='working',native_id=str(uuid5(UUID(ident),'working')),launched=0,result=encode(public))
                    return True
                self.update_job(ident,status='done',result=encode(public)); return True
            if op in {'working','original'}:
                if status!='export_finished': raise PhotoError('Příprava souborů nedokončena.')
                results=result.get('items',[])
                if len(results)!=len(data['items']) or {x.get('asset_id') for x in results}!={x['asset_id'] for x in data['items']}:
                    raise PhotoError('Soubor neodpovídá výběru.')
                with self.connect() as db:
                    for r in results:
                        p=self.bridge.file(r['file'])
                        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']: raise PhotoError('Kopie neprošla ověřením.')
                        if op=='working':
                            thumb=self.bridge.file(r['thumb'])
                            if not thumb.is_file(): raise PhotoError('Náhled není dostupný.')
                            db.execute('UPDATE photos SET working=?,thumb=? WHERE asset_id=?',(r['file'],r['thumb'],r['asset_id']))
                        else: db.execute('UPDATE photos SET original=? WHERE asset_id=?',(r['file'],r['asset_id']))
                public=json.loads(row['result'])
                if op=='original': public['ids']=data['ids']
                self.update_job(ident,status='done',result=encode(public)); return True
            if op=='authorize' and status=='authorization_finished': self.update_job(ident,status='done'); return True
            raise PhotoError('Neočekávaný výsledek operace.')
        except Exception as exc:
            # Native errors may carry private paths/identities: never return those over HTTP.
            uncertain=op in {'delete','delete_copies'}
            self.update_job(ident,status='uncertain' if uncertain else 'failed',
                message=('Výsledek mazání je nejistý; nic se neopakuje.' if uncertain else str(exc) if isinstance(exc,PhotoError) else 'Operace se nedokončila. Zkontroluj oprávnění, Fotky a volné místo.'))
            return True
