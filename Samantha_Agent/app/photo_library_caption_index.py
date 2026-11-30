"""Local FTS5 + E5 caption retrieval. No App Server, image access, or paid calls."""
from __future__ import annotations

from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import selectors
import sqlite3
import subprocess
import sys
import threading
import time

from app.file_persistence import atomic_write_json, exclusive_file_lock

PROJECT=Path(__file__).resolve().parents[1]
CONFIG=PROJECT/'config/photo_caption_index.json'
ROOT=Path.home()/'Library/Application Support/SamanthaPhotoLibrary/caption_index'
SEARCH_PROTOCOL='caption-local-rrf-and-v1'


def encoded(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(value):return hashlib.sha256(encoded(value).encode()).hexdigest()


def config():
    value=json.loads(CONFIG.read_text())
    if value.get('schema')!=1 or value['encoder']['dimensions']!=384:raise ValueError('Neplatné nastavení místního indexu.')
    return value


def identity():return digest(config()['encoder'])


def safe_root(root):
    root=Path(root).absolute()
    if root!=root.resolve():raise ValueError('Neplatná cesta textového indexu.')
    return root


def caption_text(caption):
    parts=[caption['description'],caption.get('scene','')]
    for item in caption.get('objects',[]):
        parts.append('Objekt: '+item['name']+'; vlastní barva: '+item['color']+'; '+', '.join(item['attributes'])+'; '+item['location'])
    parts+=caption.get('visible_text',[])+caption.get('uncertainties',[])
    text='\n'.join(x for x in parts if x)
    if not text or len(text)>100_000:raise ValueError('Neplatná délka popisu pro index.')
    return text


class E5Encoder:
    """Runs inside the isolated worker; artifacts are checked once on loading."""
    def __init__(self,root=ROOT,*,require_probe=True):
        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer
        self.np=np;self.root=safe_root(root);self.spec=config()['encoder'];self.identity=identity();self.dimensions=384
        if require_probe:
            proof=json.loads((self.root/'probe.json').read_text())
            if proof.get('accepted') is not True or proof.get('encoder_identity')!=self.identity:raise ValueError('Chybí přijatá místní zkouška významového indexu.')
        for name,entry in self.spec['files'].items():
            path=self.root/'model'/name
            if path!=path.resolve() or path.stat().st_size!=entry['bytes'] or hashlib.sha256(path.read_bytes()).hexdigest()!=entry['sha256']:raise ValueError('Místní model nebo tokenizer se změnil.')
        options=ort.SessionOptions();options.intra_op_num_threads=2;options.inter_op_num_threads=1
        self.session=ort.InferenceSession(str(self.root/'model/model.onnx'),sess_options=options,providers=['CPUExecutionProvider'])
        self.inputs={x.name for x in self.session.get_inputs()}
        self.tokenizer=Tokenizer.from_file(str(self.root/'model/tokenizer.json'))
        self.tokenizer.no_truncation();self.tokenizer.no_padding()

    def encode(self,texts,kind):
        np=self.np
        if kind not in {'query','passage'} or not 1<=len(texts)<=32:raise ValueError('Neplatná dávka významového indexu.')
        chunks=[];owners=[]
        # A trailing standalone space creates a separate SentencePiece token;
        # derive the fixed prefix without it, preserving the original text tokens.
        prefix=self.tokenizer.encode(kind+':').ids[:-1]
        capacity=512-len(prefix)-1
        for owner,text in enumerate(texts):
            if not isinstance(text,str) or not 1<=len(text)<=100_000:raise ValueError('Neplatný text indexu.')
            ids=self.tokenizer.encode(kind+': '+text).ids
            if ids[:len(prefix)]!=prefix:raise ValueError('Tokenizer nedodržel prefix modelu.')
            body=ids[len(prefix):-1]
            for offset in range(0,max(1,len(body)),capacity-32):
                chunks.append(prefix+body[offset:offset+capacity]+[ids[-1]]);owners.append(owner)
                if offset+capacity>=len(body):break
        if len(chunks)>256:raise ValueError('Dávka má příliš mnoho částí; text nebyl potichu zkrácen.')
        vectors=[]
        for offset in range(0,len(chunks),8):
            part=chunks[offset:offset+8];length=max(map(len,part));pad=self.tokenizer.token_to_id('<pad>')
            if pad is None:raise ValueError('Tokenizer nemá padding.')
            ids=np.full((len(part),length),pad,dtype=np.int64);mask=np.zeros_like(ids)
            for i,row in enumerate(part):ids[i,:len(row)]=row;mask[i,:len(row)]=1
            feeds={'input_ids':ids,'attention_mask':mask}
            if 'token_type_ids' in self.inputs:feeds['token_type_ids']=np.zeros_like(ids)
            if set(feeds)!=self.inputs:raise ValueError('Model má neočekávané vstupy.')
            hidden=self.session.run(None,feeds)[0]
            if hidden.ndim!=3 or hidden.shape[:2]!=ids.shape or hidden.shape[2]!=384:raise ValueError('Neplatné výstupy lokálního modelu.')
            pooled=(hidden*mask[...,None]).sum(axis=1)/mask.sum(axis=1)[:,None]
            pooled=pooled/np.linalg.norm(pooled,axis=1,keepdims=True)
            if not np.isfinite(pooled).all():raise ValueError('Neplatné významové vektory.')
            vectors.extend(pooled.astype('<f4'))
        return {'vectors':vectors,'owners':owners,'chunks':len(chunks),'truncated':False}


class CaptionIndex:
    def __init__(self,path,encoder):
        self.path=Path(path).absolute();safe_root(self.path.parent)
        if self.path.is_symlink():raise ValueError('Neplatná databáze indexu.')
        self.path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        self.encoder=encoder;self.cache=None
        with self.connect() as db:
            db.executescript('''CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS documents(key TEXT PRIMARY KEY,text TEXT NOT NULL,text_hash TEXT NOT NULL,snapshot TEXT NOT NULL);
                CREATE VIRTUAL TABLE IF NOT EXISTS lexical USING fts5(key UNINDEXED,text,tokenize='unicode61 remove_diacritics 2');
                CREATE TABLE IF NOT EXISTS embeddings(text_hash TEXT NOT NULL,part INTEGER NOT NULL,vector BLOB NOT NULL,PRIMARY KEY(text_hash,part));''')
            current=db.execute("SELECT value FROM settings WHERE key='encoder'").fetchone()
            if current and current[0]!=encoder.identity:raise ValueError('Index patří jiné verzi modelu; vyžaduje samostatnou obnovu.')
            db.execute("INSERT OR IGNORE INTO settings VALUES('encoder',?)",(encoder.identity,))
            db.execute("INSERT OR IGNORE INTO settings VALUES('generation','0')")
        self.path.chmod(0o600)

    @contextmanager
    def connect(self):
        db=sqlite3.connect(self.path,timeout=20)
        try:
            with db:yield db
        finally:db.close()

    def sync(self,documents):
        import numpy as np
        if not isinstance(documents,list) or not 1<=len(documents)<=1000:raise ValueError('Neplatný rozsah aktualizace indexu.')
        prepared=[]
        for row in documents:
            if not isinstance(row.get('key'),str) or not 1<=len(row['key'])<=128:raise ValueError('Neplatná identita popisu.')
            text=caption_text(row['caption']);prepared.append((row['key'],text,digest(text),encoded(row['snapshot'])))
        if len({x[0] for x in prepared})!=len(prepared):raise ValueError('Opakovaná identita popisu.')
        with exclusive_file_lock(self.path.with_suffix('.update'),timeout=0):
            with self.connect() as db:
                missing={x[2]:x[1] for x in prepared if not db.execute('SELECT 1 FROM embeddings WHERE text_hash=?',(x[2],)).fetchone()}
            additions={}
            entries=list(missing.items())
            for offset in range(0,len(entries),16):
                part=entries[offset:offset+16];result=self.encoder.encode([x[1] for x in part],'passage')
                if result.get('truncated') or len(result['owners'])!=len(result['vectors']):raise ValueError('Neúplná dávka významového indexu.')
                seen=set()
                for owner,vector in zip(result['owners'],result['vectors']):
                    if type(owner) is not int or not 0<=owner<len(part):raise ValueError('Cizí část popisu.')
                    vector=np.asarray(vector,dtype='<f4')
                    if vector.shape!=(384,) or not np.isfinite(vector).all() or abs(float(np.linalg.norm(vector))-1)>.01:raise ValueError('Neplatný vektor popisu.')
                    additions.setdefault(part[owner][0],[]).append(vector.tobytes());seen.add(owner)
                if seen!=set(range(len(part))):raise ValueError('Model vynechal část vstupu.')
            changed=0
            with self.connect() as db:
                db.execute('BEGIN IMMEDIATE')
                for sha,vectors in additions.items():
                    for number,raw in enumerate(vectors):db.execute('INSERT OR IGNORE INTO embeddings VALUES(?,?,?)',(sha,number,raw))
                for key,text,sha,snapshot in prepared:
                    old=db.execute('SELECT rowid,text_hash,snapshot FROM documents WHERE key=?',(key,)).fetchone()
                    if old and old[1:]==(sha,snapshot):continue
                    if old:db.execute('DELETE FROM lexical WHERE rowid=?',(old[0],))
                    db.execute('INSERT INTO documents VALUES(?,?,?,?) ON CONFLICT(key) DO UPDATE SET text=excluded.text,text_hash=excluded.text_hash,snapshot=excluded.snapshot',(key,text,sha,snapshot))
                    rowid=db.execute('SELECT rowid FROM documents WHERE key=?',(key,)).fetchone()[0]
                    db.execute('INSERT INTO lexical(rowid,key,text) VALUES(?,?,?)',(rowid,key,text));changed+=1
                if changed:db.execute("UPDATE settings SET value=CAST(value AS INTEGER)+1 WHERE key='generation'")
        return {'changed':changed,'encoded_unique_texts':len(missing),'documents_received':len(prepared)}

    def _load(self,db):
        import numpy as np
        generation=int(db.execute("SELECT value FROM settings WHERE key='generation'").fetchone()[0])
        if self.cache and self.cache[0]==generation:return self.cache
        rows=db.execute('SELECT d.key,d.snapshot,e.vector FROM documents d JOIN embeddings e ON d.text_hash=e.text_hash ORDER BY d.key,e.part').fetchall()
        matrix=np.stack([np.frombuffer(x[2],dtype='<f4') for x in rows]) if rows else np.empty((0,384),dtype='<f4')
        if matrix.shape!=(len(rows),384) or not np.isfinite(matrix).all():raise ValueError('Index obsahuje neplatná data.')
        self.cache=(generation,rows,matrix);return self.cache

    def search(self,query,*,allowed_keys=None,limit=50,mode='hybrid',start=None,end=None):
        import numpy as np
        if not isinstance(query,str) or not 1<=len(query.strip())<=200 or type(limit) is not int or not 1<=limit<=500 or mode not in {'lexical','semantic','hybrid'}:raise ValueError('Neplatný dotaz nebo režim indexu.')
        if allowed_keys is not None and not isinstance(allowed_keys,(list,tuple,set)):raise ValueError('Neplatný rozsah indexu.')
        scope=None if allowed_keys is None else set(allowed_keys)
        if scope is not None and any(not isinstance(x,str) for x in scope):raise ValueError('Neplatný rozsah indexu.')
        from datetime import date
        for bound in (start,end):
            if bound is not None:date.fromisoformat(bound)
        if start and end and start>end:raise ValueError('Neplatné období indexu.')
        started=time.perf_counter();semantic={};lexical={}
        with self.connect() as db:
            db.execute('BEGIN')
            generation,rows,matrix=self._load(db)
            snapshots={key:json.loads(snapshot) for key,snapshot,_ in rows}
            permitted={key for key,snapshot in snapshots.items() if (scope is None or key in scope)
                and (not start or snapshot.get('created_at','')[:10]>=start)
                and (not end or bool(snapshot.get('created_at')) and snapshot['created_at'][:10]<=end)}
            if mode in {'semantic','hybrid'} and permitted:
                result=self.encoder.encode([query],'query');vectors=np.asarray(result['vectors'],dtype='<f4')
                if result.get('truncated') or not len(vectors) or vectors.shape[1:]!=(384,) or not np.isfinite(vectors).all():raise ValueError('Neplatný dotazový vektor.')
                scores=np.max(matrix@vectors.T,axis=1)
                for (key,_,_),score in zip(rows,scores):
                    if key in permitted:semantic[key]=max(semantic.get(key,-1),float(score))
            tokens=re.findall(r'[^\W_]+',query,flags=re.UNICODE)
            if mode in {'lexical','hybrid'} and tokens:
                # Only quoted words reach MATCH; user input is never FTS/SQL syntax.
                # Partial hits such as just "white" must not outrank a semantic
                # bird match merely because clothing/background is white.
                expression=' AND '.join('"'+token+'"' for token in tokens)
                for key,score in db.execute('SELECT key,bm25(lexical) FROM lexical WHERE lexical MATCH ? ORDER BY bm25(lexical),key',(expression,)):
                    if key in permitted:lexical[key]=float(-score)
        sr=sorted(semantic,key=lambda key:(-semantic[key],key));lr=sorted(lexical,key=lambda key:(-lexical[key],key))
        ranks={}
        for order in (sr,lr):
            for rank,key in enumerate(order,1):ranks[key]=ranks.get(key,0)+1/(60+rank)
        keys=sorted(ranks,key=lambda key:(-ranks[key],key))[:limit]
        return {'engine':'local_fts5_e5','mode':mode,'search_protocol':SEARCH_PROTOCOL,'encoder_identity':self.encoder.identity,'generation':generation,
            'indexed_documents':len(snapshots),'scope_documents':len(permitted),'seconds':round(time.perf_counter()-started,6),
            'paid_calls':0,'credits':0,'image_inputs':0,'truncated':False,
            'candidates':[{'key':key,'rank':i+1,'score':ranks[key],'semantic_score':semantic.get(key),
                           'lexical_score':lexical.get(key),'snapshot':snapshots[key]} for i,key in enumerate(keys)],
            'coverage':'Seřazený předvýběr uložených popisů; skóre není pravděpodobnost ani důkaz přítomnosti objektu.'}


class LocalIndexClient:
    """One warm, local worker per owner. No request is sent to any model API."""
    def __init__(self,root=ROOT):self.root=safe_root(root);self.process=None;self.lock=threading.Lock();self.counter=0
    def request(self,operation,**data):
        with self.lock:
            if self.process is None:
                python=self.root/'runtime/bin/python'
                if not python.is_file():raise ValueError('Místní index není připravený; nejprve proveď jeho setup.')
                log=self.root/'worker.log';self.log=log.open('ab')
                env={**os.environ,'HF_HUB_OFFLINE':'1','TOKENIZERS_PARALLELISM':'false','OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1'}
                self.process=subprocess.Popen([str(python),str(PROJECT/'scripts/photo_library_caption_encoder.py'),'worker','--root',str(self.root)],
                    stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,env=env)
            self.counter+=1;ident=self.counter
            raw=(encoded({'id':ident,'op':operation,**data})+'\n').encode()
            if len(raw)>4*1024*1024:raise ValueError('Dávka místního indexu je příliš velká.')
            self.process.stdin.write(raw);self.process.stdin.flush()
            with selectors.DefaultSelector() as selector:
                selector.register(self.process.stdout,selectors.EVENT_READ)
                if not selector.select(120):raise ValueError('Místní výpočet indexu překročil časový limit.')
            line=self.process.stdout.readline(8*1024*1024)
            result=json.loads(line)
            if result.get('id')!=ident:raise ValueError('Místní index vrátil jinou operaci.')
            if not result.get('ok'):raise ValueError('Místní index operaci nedokončil: '+result.get('error','neznámá chyba'))
            return result['result']
    def sync(self,documents):return self.request('sync',documents=documents)
    def search(self,query,**kwargs):return self.request('search',query=query,**kwargs)
    def close(self):
        if self.process:
            self.process.stdin.close()
            try:self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:self.process.terminate();self.process.wait(timeout=5)
            self.process.stdout.close();self.log.close();self.process=None
