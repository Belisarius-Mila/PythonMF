"""Explicit Mac-only Vision/OCR index. Searches never start a media analysis."""
import json
from pathlib import Path
import subprocess
import threading
import time

from PIL import ImageChops, ImageStat

from app.personal_connector import ConnectorError
from app.personal_connector_archive import _archive, fetch, permitted, scope
from app.personal_connector_archive_files import available, original
from app.personal_connector_export import digest
from app.personal_connector_groups import scope_error
from app.personal_connector_media_files import (
    _ffmpeg, _frame, _jpeg, checked_file, local_stamp, make_preview, media_folders,
)
from app.personal_connector_search import APPLE_EPOCH, _alias
from app.personal_connector_semantics import vector

_LOCK = threading.Lock()
_ENV = {'HOME':str(Path.home()), 'PATH':'/usr/bin:/bin'}
_FORMAT = {'video/mp4':'mov','video/quicktime':'mov','audio/ogg':'ogg','audio/mpeg':'mp3',
           'audio/mp4':'mov','audio/wav':'wav'}


def indexed(connector,grant):
    with _archive(connector) as db:
        if db is None or not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='features'").fetchone():
            return {}
        return {key:json.loads(data) for key,data in db.execute(
            'SELECT id,data FROM features WHERE channel=?',(scope(grant,True),))}


def _frames(source,duration):
    """Estimate cuts on a bounded sample. Keep the first view and strongest changes."""
    exe=_ffmpeg()
    end=time.monotonic()+14
    selected=[]
    previous=None
    n=min(16,max(1,int((duration or 0)*2)))
    for index in range(n):
        pos=round((index+.5)*(duration or 0)/n,3) if n>1 else 0
        left=end-time.monotonic()
        if left<=0:
            break
        frame=_frame(exe,source,pos,min(left,3))
        if frame is None:
            continue
        small=frame.resize((32,18))
        change=255 if previous is None else sum(ImageStat.Stat(ImageChops.difference(small,previous)).mean)/3
        if change>=25:
            selected.append((change,pos,frame))
        previous=small
    if not selected:
        raise ConnectorError('PREVIEW_UNAVAILABLE','Ve videu se nepodařilo načíst žádný snímek.')
    strongest=sorted(selected,key=lambda x:-x[0])[:6]
    return [(pos,_jpeg(frame)['data']) for _,pos,frame in sorted(strongest,key=lambda x:x[1])]


_CZECH = {
    'people':'lidé', 'person':'člověk', 'family':'rodina', 'baby':'dítě', 'child':'dítě',
    'portrait':'portrét', 'mountain':'hora', 'mountains':'hory', 'lake':'jezero', 'sky':'obloha',
    'sea':'moře', 'beach':'pláž', 'forest':'les', 'water':'voda', 'bridge':'most',
    'building':'budova', 'nature':'příroda', 'tree':'strom', 'garden':'zahrada', 'table':'stůl',
    'flower':'květina', 'outdoor':'venkovní prostředí', 'outdoors':'venkovní prostředí',
    'indoor':'interiér', 'indoors':'interiér', 'room':'místnost', 'food':'jídlo',
    'car':'auto', 'dog':'pes', 'cat':'kočka', 'document':'dokument', 'text':'text',
    'landscape':'krajina', 'sunset':'západ slunce', 'snow':'sníh', 'animal':'zvíře',
}


def _caption(labels):
    words=list(dict.fromkeys(_CZECH.get(label.casefold(),label) for label in labels))
    if not words:
        return 'Obsah nerozpoznán'
    return 'Na snímku se pravděpodobně objevuje ' + words[0] + (
        '. Další možné prvky jsou '+', '.join(words[1:]) if len(words)>1 else '')+'.'


def _vision(samples):
    program=Path(__file__).with_name('personal_connector_vision.swift')
    job=subprocess.run(['/usr/bin/swift',str(program)],input=json.dumps([s[1] for s in samples]).encode(),
                       capture_output=True,check=True,timeout=45,env=_ENV)
    scenes=[]
    for (pos,_),result in zip(samples,json.loads(job.stdout),strict=True):
        description=_caption(result['labels'])
        scenes.append(dict(seconds=pos,description=description,ocr=result['text']))
    return scenes


def _speech_tools():
    model=Path.home()/'Library/Application Support/SamanthaWhatsApp/ggml-base.bin'
    cli=next((p for p in (Path('/opt/homebrew/bin/whisper-cli'),Path('/usr/local/bin/whisper-cli'))
              if p.is_file()),None)
    if not cli or not model.is_file() or model.is_symlink():
        raise ConnectorError('SEARCH_INDEX_UNAVAILABLE','Chybí místní whisper-cli nebo model ggml-base. Nic se nestáhlo.')
    return str(cli),str(model)


def _speech(source,mime,tools):
    # Fixed local files only. Limit audio to the first five minutes. No intermediate files.
    source.seek(0)
    fd=source.fileno()
    fmt=_FORMAT[mime]
    cmd=[_ffmpeg(),'-nostdin','-v','error','-threads','1','-max_alloc','67108864',
         '-protocol_whitelist','fd','-f',fmt]
    if fmt=='mov':
        cmd+=['-enable_drefs','0','-use_absolute_path','0']
    cmd+=['-fd',str(fd),'-i','fd:','-map','0:a:0','-vn','-sn','-dn','-t','300',
          '-map_metadata','-1','-ac','1','-ar','16000','-c:a','pcm_s16le','-f','wav','pipe:1']
    audio=subprocess.run(cmd,stdin=subprocess.DEVNULL,pass_fds=(fd,),capture_output=True,env=_ENV,
                         timeout=30,check=True)
    cli,model=tools
    job=subprocess.run([cli,'-m',model,'-l','auto','-nt','-np','-f','-'],input=audio.stdout,
                       capture_output=True,env=_ENV,check=True,timeout=180)
    return job.stdout.decode('utf-8').strip()[:12000]


def _describe(source,item,kind,tools):
    sha=digest(source,item.size)
    source.seek(0)
    if kind=='photo':
        samples=[(None,make_preview(source,kind,item.duration)['preview']['data'])]
    else:
        samples=_frames(source,item.duration) if kind=='video' else []
    scenes=_vision(samples) if samples else []
    transcript=_speech(source,item.mime,tools) if tools else ''
    description=' '.join(s['description'] for s in scenes if s['description']!='Obsah nerozpoznán')
    text=' '.join(s['ocr'] for s in scenes)
    content=' '.join([description[:400],text[:300],transcript[:295]]).strip()
    return dict(sha=sha,scenes=scenes,transcript=transcript,speech=bool(tools),
                vector=vector(content,'passage') if content else None)


def _select(connector,key,grant,kind,features,speech,expected=None):
    from app.personal_connector_media import _items, _locator, _scope, _previewable
    archived=fetch(connector,grant,True,include_undated=True)
    with _scope(connector,key) as (db,chats,allowed,_,_):
        alias,phone,current=allowed[key]
        if current!=grant or grant['chat'] not in chats:
            scope_error()
        folders=media_folders(phone,grant)
        for item,actual,row in _items(db,grant['chat'],phone is None,0,253402300799-APPLE_EPOCH,archived):
            if actual!=kind or not item.size:
                continue
            token=_locator(grant,item,0,row)
            if expected and token!=expected:
                continue
            stamp=available(row) if row else local_stamp(item.relative,item.size,folders)
            if not stamp or (kind=='audio' and (item.mime not in _FORMAT or item.size>128*1024**2)):
                continue
            if kind!='audio' and not _previewable(item,kind,stamp):
                continue
            cached=features.get(token)
            if cached and cached['stamp']==list(stamp) and (not speech or cached['speech']):
                continue
            return token,item,row,stamp,folders
    return None


def analyze(connector,request):
    if (set(request)!={'action','alias','media_type','confirmed','speech'}
            or request['confirmed'] is not True or type(request['speech']) is not bool
            or request['media_type'] not in ('photo','video','audio')
            or request['media_type']=='audio' and not request['speech']
            or request['media_type']=='photo' and request['speech']):
        raise ConnectorError('INVALID_ARGUMENTS','Potvrď místní analýzu vybraného typu přílohy.')
    key=_alias(request['alias']).casefold()
    grant=permitted(connector,key)
    if not grant.get('media_nonce'):
        raise ConnectorError('MEDIA_DISABLED','Přílohy vybraného chatu nejsou povolené.')
    if not _LOCK.acquire(blocking=False):
        raise ConnectorError('RESOURCE_LIMIT','Jiná analýza už probíhá.')
    try:
        kind=request['media_type']
        tools=_speech_tools() if request['speech'] else None
        candidate=_select(connector,key,grant,kind,indexed(connector,grant),bool(tools))
        if not candidate:
            return dict(indexed=0)
        token,item,row,stamp,folders=candidate
        with original(row) if row else checked_file(item.relative,item.size,folders,stamp) as source:
            data=_describe(source,item,kind,tools)
        if _select(connector,key,grant,kind,{},bool(tools),token)!=candidate:
            scope_error()
        with _archive(connector,True) as db:
            if permitted(connector,key)!=grant:
                scope_error()
            db.execute('INSERT OR REPLACE INTO features VALUES(?,?,?)',
                       (scope(grant,True),token,json.dumps(dict(data,stamp=stamp),ensure_ascii=False)))
        return dict(indexed=1,scenes=len(data['scenes']),semantic=bool(data['vector']),
                    speech=bool(data['transcript']))
    except ConnectorError:
        raise
    except (OSError,ValueError,subprocess.SubprocessError):
        raise ConnectorError('PREVIEW_UNAVAILABLE','Místní analýza přílohy selhala. Zkontroluj formát a dostupnost nástrojů.') from None
    finally:
        _LOCK.release()
