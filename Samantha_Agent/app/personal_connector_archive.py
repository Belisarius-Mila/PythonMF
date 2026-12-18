"""Private archive of explicitly selected exports. The live WhatsApp store stays read-only."""
from collections import Counter
from contextlib import contextmanager, closing
from datetime import datetime
import json
import os
from pathlib import Path
import secrets
import shutil
import sqlite3
import stat
import subprocess
import threading
import time
import zipfile

from app.personal_connector import ConnectorError
from app.personal_connector_archive_files import archive_root, available, original, retain, target
from app.personal_connector_export import digest, read_export, reject, stamp, MIB
from app.personal_connector_groups import scope_error
from app.personal_connector_search import APPLE_EPOCH, PRAGUE, _alias, _history, _permissions, _verified_chats
from app.personal_connector_whatsapp import encoded, fingerprint

_PLANS={}
_LOCK=threading.Lock()
_IMPORT=threading.Lock()
TTL=600


def scope(grant,media):
    return fingerprint([grant['store'],grant['chat'],grant['nonce'],grant['media_nonce'] if media else None])


def permitted(connector,alias):
    key=_alias(alias).casefold()
    permissions,_=_permissions(connector,key)
    with _history() as (db,identity):
        _verified_chats(db,identity,permissions)
    return permissions[key][2]


def _pick(folder=False):
    # No shell interpolation and no paths accepted over HTTP or MCP.
    command=('POSIX path of (choose folder with prompt "Vyber soukromou složku na externím disku")'
             if folder else 'POSIX path of (choose file with prompt "Vyber export WhatsAppu nebo jednu přílohu")')
    result=subprocess.run(['/usr/bin/osascript','-e',command],stdin=subprocess.DEVNULL,
                          capture_output=True,text=True,timeout=120,check=False)
    if result.returncode or not result.stdout.endswith('\n') or '\n' in result.stdout[:-1]:
        reject('Výběr byl zrušen nebo není dostupný na tomto Macu.')
    path=Path(result.stdout[:-1])
    if not path.is_absolute():
        reject()
    return path


@contextmanager
def _archive(connector,write=False):
    root=archive_root(connector,create=write)
    path=root/'whatsapp-history.sqlite3'
    if root.resolve()!=root or any(Path(str(path)+suffix).is_symlink() for suffix in ('','-shm','-wal','-journal')):
        reject('Neověřené úložiště archivu.')
    if not write and not path.exists():
        yield None
        return
    if write:
        fd=os.open(path,os.O_CREAT|os.O_NOFOLLOW|os.O_RDWR|os.O_NONBLOCK,0o600)
        os.close(fd)
    info=path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink!=1 or info.st_uid!=os.getuid()
            or info.st_mode & 0o077):
        reject('Archiv není soukromý.')
    with closing(sqlite3.connect(path.as_uri()+('?mode=rw' if write else '?mode=ro'),uri=True,timeout=3)) as db:
        db.execute('PRAGMA trusted_schema=OFF')
        db.execute('PRAGMA temp_store=MEMORY')
        if write:
            db.execute('CREATE TABLE IF NOT EXISTS items (id TEXT PRIMARY KEY, channel TEXT NOT NULL, '
                       'kind TEXT NOT NULL, sent INTEGER, data TEXT NOT NULL)')
            db.execute('CREATE INDEX IF NOT EXISTS timeline ON items(channel,kind,sent)')
            db.execute('CREATE TABLE IF NOT EXISTS imports (id TEXT PRIMARY KEY,channel TEXT,imported INTEGER,source TEXT)')
            db.execute('CREATE TABLE IF NOT EXISTS features (channel TEXT,id TEXT,data TEXT, PRIMARY KEY(channel,id))')
            db.execute('BEGIN IMMEDIATE')
        else:
            db.execute('PRAGMA query_only=ON')
            db.execute('BEGIN')
        yield db
        if write:
            db.commit()


def fetch(connector,grant,media,start=0,end=253402300799,*,include_undated=False):
    if media and not grant.get('media_nonce'):
        return []
    with _archive(connector) as db:
        if db is None:
            return []
        rows=db.execute("""SELECT id,data FROM items WHERE channel=? AND
                           ((sent>=? AND sent<?) OR (sent IS NULL AND ?))
                           ORDER BY sent DESC,id""",(scope(grant,media),start,end,int(include_undated)))
        return [dict(json.loads(data),id=key) for key,data in rows]


def _date(value):
    return datetime.fromtimestamp(value+APPLE_EPOCH,PRAGUE).isoformat(timespec='seconds') if value is not None else None


def summary(connector,grant,period,first):
    result={}
    for media in (False,True):
        if media and not grant.get('media_nonce'):
            continue
        with _archive(connector) as db:
            if db is None:
                continue
            count,old,new,inside,earlier,undated=db.execute("""
                SELECT count(*),min(sent),max(sent),sum(sent>=? AND sent<?),sum(sent<?),sum(sent IS NULL)
                FROM items WHERE channel=?""",(*period,first,scope(grant,media))).fetchone()
            if count:
                result['media' if media else 'text']=dict(records=count,first=_date(old),last=_date(new),
                    in_period=inside or 0,earlier_than_mac=earlier if first is not None else None,undated=undated or 0)
    return result


def _overview(rows,sizes):
    dated=[r['stamp'] for r in rows if r['stamp'] is not None]
    wanted={r['filename'].casefold() for r in rows if r['filename']}
    found=wanted & sizes.keys()
    return dict(records=len(rows),first=_date(min(dated)) if dated else None,last=_date(max(dated)) if dated else None,
                media_records=sum(r['kind']!='text' for r in rows),files=len(found),
                omitted=sum(r['kind']!='text' and not r['filename'] for r in rows),
                missing_files=len(wanted-found),
                unreferenced=len(sizes.keys()-wanted),bytes=sum(sizes[k] for k in found))


def _plan(connector,request):
    if (set(request)!={'action','alias','order','me','external'} or type(request['external']) is not bool
            or request['order'] not in ('dmy','mdy') or not isinstance(request['me'],str)
            or len(request['me'])>100):
        reject()
    alias=_alias(request['alias'])
    grant=permitted(connector,alias)
    path=_pick()
    with read_export(path,request['order']) as (source,rows,sizes,_,ignored,ambiguous,info):
        stats=_overview(rows,sizes)
        if stats['media_records'] and not grant.get('media_nonce'):
            raise ConnectorError('MEDIA_DISABLED','Nejdřív povol přílohy pro vybraný chat.')
        me=request['me'].strip()
        if me and source!='standalone' and not any(r['sender']==me for r in rows):
            reject('Tvoje jméno se v exportu přesně neshoduje. Oprav ho nebo ponech prázdné.')
        signature=stamp(info)
    external=request['external'] and bool(stats['files'])
    home=archive_root(connector)
    root=target(_pick(True),True) if external else (target(home,False) if home.exists() else None)
    if permitted(connector,alias)!=grant:
        scope_error()
    token=secrets.token_urlsafe(24)
    with _LOCK:
        now=time.monotonic()
        for key in list(_PLANS):
            if now>=_PLANS[key]['expires']:
                _PLANS.pop(key)
        if len(_PLANS)>=16:
            reject('Počkej na vypršení starých výběrů.')
        _PLANS[token]=dict(expires=now+TTL,root=root,home=home,path=path,order=request['order'],me=me,
                           signature=signature,alias=alias,grant=grant,private=connector.private_root)
    return dict(**stats,alias=alias,source=source,input=path.name,ignored=ignored,ambiguous_times=ambiguous,
                target=str(Path(root['folder']).name) if external else 'Soukromý archiv na Macu',
                token=token,ttl_seconds=TTL)


def _event(item):
    return item['stamp'],item['sender'],item['kind']


def _records(db,grant,rows,sizes,open_entry,plan,source,info):
    inserted=updated=skipped=files=0
    objects={}
    media=scope(grant,True) if grant.get('media_nonce') else None
    existing={}
    stored={}
    events={}
    counts=Counter(_event(row) for row in rows if row['kind']!='text')
    if media:
        for ident,data in db.execute('SELECT id,data FROM items WHERE channel=?',(media,)):
            item=json.loads(data)
            if item.get('sha'):
                stored[item['sha']]=item
            if item['stamp'] is not None:
                events.setdefault(_event(item),[]).append((ident,item))
            if item.get('filename'):
                existing.setdefault(item['filename'].casefold(),[]).append((ident,item))
    for message in rows:
        is_media=message['kind']!='text'
        channel=media if is_media else scope(grant,False)
        if not channel:
            scope_error()
        row=dict(message,source=source,mine=message['sender']==plan['me'] if plan['me'] and message['sender'] else None)
        key=message['filename'].casefold() if message['filename'] else None
        if key and key in sizes:
            if key not in objects:
                with open_entry(key) as raw:
                    sha=digest(raw,sizes[key])
                previous=stored.get(sha)
                if previous and available(previous):
                    # An incremental import does not migrate files between volumes.
                    with original(previous):
                        attrs=('location','sha','signature','size','duration','captured_at',
                               'width','height','container_created')
                        objects[key]={field:previous[field] for field in attrs if field in previous}
                else:
                    if shutil.disk_usage(plan['root']['folder']).free < sizes[key]+512*MIB:
                        reject('Na zvoleném disku není dost volného místa.')
                    objects[key]=retain(plan['root'],open_entry,key,sizes[key],sha,message['mime'])
                    stored[sha]=objects[key]
                files+=1
            row.update(objects[key])
            if source=='standalone':
                row['file_created']=getattr(info,'st_birthtime',None)
        ident=fingerprint([channel,message])
        if is_media and source!='standalone':
            # Exporting with/without media may rename or omit the attachment marker.
            # Do not coalesce two different messages sent during the same second.
            previous=events.get(_event(message),[])
            if len(previous)==counts[_event(message)]==1:
                prior_id,prior_item=previous[0]
                compatible=not (row['body'] and prior_item['body'] and row['body']!=prior_item['body'])
                prior_key=(prior_item['filename'] or '').casefold()
                if compatible and (not prior_key or not key or key==prior_key or
                                   (row.get('sha') and row['sha']==prior_item.get('sha'))):
                    ident=prior_id
            elif not previous and key and len(existing.get(key,[]))==1 and counts[_event(message)]==1:
                prior_id,prior_item=existing[key][0]
                if (prior_item['stamp'] is None and prior_item.get('sha') and
                        prior_item['sha']==row.get('sha')):
                    ident=prior_id
                    row['file_created']=prior_item.get('file_created')
        if key and source=='standalone':
            matches=existing.get(key,[])
            if len(matches)==1 and matches[0][1].get('sha') in (None,row['sha']):
                ident,old=matches[0]
                row={**old,**objects[key],'file_created':row['file_created'],'file_source':source}
            else:
                duplicate=db.execute('SELECT data FROM items WHERE id=?',(ident,)).fetchone()
                if duplicate and json.loads(duplicate[0]).get('sha')!=row['sha']:
                    ident=fingerprint([channel,message,row['sha']])
        old=db.execute('SELECT data FROM items WHERE id=?',(ident,)).fetchone()
        if old:
            prior=json.loads(old[0])
            if prior.get('sha') and row.get('sha') and prior['sha']!=row['sha']:
                reject('Stejná zpráva má odlišný obsah přílohy. Zkontroluj výběr chatu.')
            enrich_sender=prior['mine'] is None and row['mine'] is not None
            enrich_time=prior['stamp'] is None and row['stamp'] is not None
            if (not row.get('sha') or prior.get('sha') and available(prior)) and not enrich_time:
                # Preserve a good file when replaying a text-only export. A named
                # reference can still enrich an omission before the file arrives.
                changes={}
                if enrich_sender:
                    changes['mine']=row['mine']
                if not prior['filename'] and key:
                    changes.update(filename=row['filename'],mime=row['mime'])
                if not prior['body'] and row['body']:
                    changes['body']=row['body']
                if not changes:
                    skipped+=1
                    continue
                row={**prior,**changes}
            if not row['body']:
                row['body']=prior['body']
            if row['mine'] is None:
                row['mine']=prior['mine']
            updated+=1
        else:
            inserted+=1
        db.execute('INSERT OR REPLACE INTO items VALUES (?,?,?,?,?)',
                   (ident,channel,row['kind'],row['stamp'],encoded(row)))
    return dict(added=inserted,updated=updated,unchanged=skipped,files_checked=files)


def _commit(connector,request):
    if (set(request)!={'action','token','confirmed'} or request['confirmed'] is not True
            or not isinstance(request['token'],str)):
        reject('Potvrď přesně vybraný import.')
    with _LOCK:
        plan=_PLANS.pop(request['token'],None)
    if not plan or plan['expires']<=time.monotonic() or plan['private']!=connector.private_root:
        reject('Výběr vypršel. Proveď kontrolu exportu znovu.')
    alias,grant=plan['alias'],plan['grant']
    if permitted(connector,alias)!=grant:
        scope_error()
    if not _IMPORT.acquire(blocking=False):
        reject('Jiný import již probíhá.')
    try:
        if plan['home']!=archive_root(connector):
            reject('Umístění archivu se změnilo. Zkontroluj výběr znovu.')
        if plan['root'] is None:
            if plan['home'].exists():
                reject('Složka archivu vznikla po kontrole. Zkontroluj výběr znovu.')
            plan['root']=target(archive_root(connector,create=True),False)
        location=plan['root']
        if target(Path(location['folder']),location['external'])!=location:
            reject('Zvolený disk již není dostupný.')
        with _archive(connector,True) as db:
            with read_export(plan['path'],plan['order']) as (source,rows,sizes,opener,_,_,info):
                if stamp(info)!=plan['signature']:
                    reject('Od kontroly se soubor změnil. Zvol jej znovu.')
                result=_records(db,grant,rows,sizes,opener,plan,source,info)
                db.execute('INSERT OR IGNORE INTO imports VALUES(?,?,?,?)',
                           (fingerprint([scope(grant,False),source,plan['signature']]),
                            scope(grant,False),int(time.time()),source))
            if permitted(connector,alias)!=grant:
                scope_error()
        return dict(alias=alias,**result)
    finally:
        _IMPORT.release()


def archive_control(connector,request):
    try:
        if request.get('action')=='archive_analyze':
            if request.get('media_type')=='visual_photo':
                from app.personal_connector_visual import analyze_photos
                return analyze_photos(connector,request)
            from app.personal_connector_analysis import analyze
            return analyze(connector,request)
        if request.get('action')=='archive_plan':
            return _plan(connector,request)
        if request.get('action')=='archive_import':
            return _commit(connector,request)
        reject()
    except ConnectorError:
        raise
    except (OSError,ValueError,RuntimeError,zipfile.BadZipFile,sqlite3.Error,EOFError,subprocess.SubprocessError):
        reject('Import se nezdařil. Zkontroluj soubor, formát a dostupnost disku.')
