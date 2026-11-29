#!/usr/bin/env python3
"""Isolated local caption index setup, semantic probe and warm JSON worker."""
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from app.photo_library_caption_index import ROOT,PROJECT,config,identity,E5Encoder,CaptionIndex,encoded,safe_root
from app.file_persistence import atomic_write_json,exclusive_file_lock


def setup(*,confirmed=False):
    if confirmed is not True:raise ValueError('Místní instalace vyžaduje potvrzení.')
    import hashlib,os,shutil,ssl,subprocess,urllib.request
    import certifi
    root=safe_root(ROOT);root.mkdir(parents=True,exist_ok=True,mode=0o700)
    spec=config()
    with exclusive_file_lock(root/'setup',timeout=0):
        if shutil.disk_usage(root).free<2*1024**3:raise ValueError('Pro oddělenou instalaci není dost volného místa.')
        runtime=root/'runtime';model=root/'model';model.mkdir(exist_ok=True,mode=0o700)
        if runtime!=runtime.resolve() or model!=model.resolve():raise ValueError('Neplatná instalační cesta.')
        python=runtime/'bin/python'
        if not python.exists():subprocess.run([sys.executable,'-m','venv',str(runtime)],check=True,timeout=60)
        with (root/'installation.log').open('ab') as log:
            subprocess.run([str(python),'-m','pip','install','--only-binary=:all:','--index-url','https://pypi.org/simple',*spec['runtime_packages']],
                env={**os.environ,'PIP_CACHE_DIR':str(root/'package_cache')},stdout=log,stderr=log,check=True,timeout=240)
        context=ssl.create_default_context(cafile=certifi.where())
        for name,entry in spec['encoder']['files'].items():
            target=model/name
            if target!=target.resolve():raise ValueError('Neplatná cesta souboru modelu.')
            if target.exists():
                if target.stat().st_size!=entry['bytes'] or hashlib.sha256(target.read_bytes()).hexdigest()!=entry['sha256']:raise ValueError('Existující model se změnil; nepřepisuji jej.')
                continue
            url='https://huggingface.co/'+spec['encoder']['model']+'/resolve/'+spec['encoder']['revision']+'/'+entry['source']
            temporary=target.with_suffix(target.suffix+'.download')
            if temporary!=temporary.resolve():raise ValueError('Neplatná cesta stahování.')
            sha=hashlib.sha256();size=0
            with urllib.request.urlopen(url,context=context,timeout=30) as response,temporary.open('wb') as output:
                while True:
                    chunk=response.read(1024*1024)
                    if not chunk:break
                    size+=len(chunk)
                    if size>entry['bytes']:raise ValueError('Stahovaný soubor je větší než schválený model.')
                    sha.update(chunk);output.write(chunk)
            temporary.chmod(0o600)
            if size!=entry['bytes'] or sha.hexdigest()!=entry['sha256']:raise ValueError('Otisk stahovaného modelu nesouhlasí.')
            temporary.replace(target)
        atomic_write_json(root/'installation.json',{'encoder_identity':identity(),'packages':spec['runtime_packages'],'api_credits':0})
        result=subprocess.run([str(python),str(Path(__file__).resolve()),'probe'],capture_output=True,text=True,check=True,timeout=120)
        proof=json.loads(result.stdout)
        if proof.get('accepted') is not True:raise ValueError('Místní významový model neprošel českou zkouškou.')
        return proof


def probe():
    import numpy as np,time
    started=time.perf_counter();encoder=E5Encoder(require_probe=False)
    passages=['Na rybníce pluje labuť s dlouhým krkem a světlým peřím.',
              'Žena jede po cyklostezce a šlape do pedálů svého jízdního kola.',
              'Malé dítě objímá velkou plyšovou lišku s oranžovým kožíškem.',
              'Černý kos sedí před bílou zdí domu.',
              'Na stole stojí váza se žlutými květinami.']
    queries=['bílý pták u vody','člověk na bicyklu','dítě s plyšovým zvířetem']
    p=encoder.encode(passages,'passage');q=encoder.encode(queries,'query')
    scores=np.asarray(q['vectors'])@np.asarray(p['vectors']).T
    order=np.argmax(scores,axis=1).tolist()
    rankings=np.argsort(-scores,axis=1).tolist()
    expected_ranks=[rankings[i].index(i)+1 for i in range(len(queries))]
    # This is a broad retrieval encoder, not an attribute classifier. Keep the
    # failed top-1 result visible; the acceptance contract is candidate recall@3.
    proof={'accepted':all(rank<=3 for rank in expected_ranks),'criterion':'synthetic_candidate_recall_at_3',
           'top1_all_correct':order==[0,1,2],'expected_ranks':expected_ranks,
           'encoder_identity':encoder.identity,'queries':len(queries),'top1_indices':order,
           'seconds':round(time.perf_counter()-started,3),'api_credits':0,'private_texts':0,'remote_inference':False}
    if proof['accepted']:atomic_write_json(ROOT/'probe.json',proof)
    return proof


def worker(root=ROOT):
    root=safe_root(root)
    index=None
    for line in sys.stdin.buffer:
        if len(line)>4*1024*1024:raise ValueError('Příliš velký požadavek místního indexu.')
        ident=None
        try:
            data=json.loads(line);ident=data['id'];operation=data['op']
            if index is None:index=CaptionIndex(root/'index.sqlite3',E5Encoder(root))
            if operation=='sync' and set(data)=={'id','op','documents'}:result=index.sync(data['documents'])
            elif operation=='search' and set(data).issubset({'id','op','query','allowed_keys','limit','mode','start','end'}):
                result=index.search(**{k:v for k,v in data.items() if k not in {'id','op'}})
            else:raise ValueError('Neplatná operace místního indexu.')
            answer={'id':ident,'ok':True,'result':result}
        except Exception as exc:
            answer={'id':ident,'ok':False,'error':type(exc).__name__}
        sys.stdout.write(encoded(answer)+'\n');sys.stdout.flush()


if __name__=='__main__':
    action=sys.argv[1] if len(sys.argv)>1 else ''
    if action=='worker':
        root=Path(sys.argv[sys.argv.index('--root')+1]) if '--root' in sys.argv else ROOT
        worker(root)
    elif action=='probe':print(encoded(probe()))
    elif action=='setup':print(encoded(setup(confirmed='--confirmed' in sys.argv)))
    else:raise SystemExit('Použij setup --confirmed, probe nebo worker.')
