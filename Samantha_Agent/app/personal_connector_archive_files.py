"""Private content-addressed media, with an explicit target and no fallback on unplug."""
from contextlib import contextmanager, ExitStack
from functools import lru_cache
from pathlib import Path
import hashlib
import json
import math
import os
import re
import stat
import subprocess

from PIL import Image

from app.personal_connector import ConnectorError, _dataless, _volume_uuid
from app.personal_connector_export import digest, stamp, reject, MIB


def archive_root(connector, *, create=False):
    """Local history is separate from the connector's credentials and from Desktop."""
    legacy=connector.private_root
    if connector.archive_root!=legacy and any(os.path.lexists(legacy/name)
            for name in ('whatsapp-history.sqlite3','Samantha-WhatsApp')):
        reject('Před použitím archivu je potřeba dokončit ověřený přesun původních dat mimo iCloud Drive.')
    return local_home(connector,create=create)


def local_home(connector, *, create=False):
    root=connector.archive_root
    if root.resolve()!=root:
        reject('Složka archivu nesmí být odkaz.')
    if root!=connector.private_root:
        support=Path.home()/'Library/Application Support'
        if root!=support/'SamanthaWhatsApp/Archive' or not support.is_dir():
            reject('Místní úložiště archivu není k dispozici.')
        for folder in (root.parent,root):
            if create:
                folder.mkdir(mode=0o700,exist_ok=True)
            if not os.path.lexists(folder):
                break
            info=folder.lstat()
            if (not stat.S_ISDIR(info.st_mode) or info.st_uid!=os.getuid()
                    or info.st_dev!=support.stat().st_dev or info.st_mode & 0o022):
                reject('Neověřená složka místního archivu.')
    if root.exists():
        info=root.lstat()
        if not stat.S_ISDIR(info.st_mode) or info.st_uid!=os.getuid() or info.st_mode & 0o077:
            reject('Složka archivu není soukromá.')
    return root


def target(path,external):
    path=Path(path)
    if path.resolve()!=path or not path.is_dir():
        reject('Složka archivu musí být skutečný místní adresář.')
    if external:
        if len(path.parts)<3 or path.parts[1]!='Volumes':
            reject('Vyber složku na připojeném externím disku.')
        volume=Path(*path.parts[:3])
        if not volume.is_mount() or volume.stat().st_dev!=path.stat().st_dev:
            reject('Nelze ověřit připojení vybraného svazku.')
    handle=os.open(path,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        info=os.fstat(handle)
        uuid=_volume_uuid(handle) if external else None
        if external and not uuid:
            reject('Chybí jednoznačná identita externího svazku.')
        return dict(folder=str(path),inode=info.st_ino,volume=uuid,external=external)
    finally:
        os.close(handle)


@contextmanager
def _directory(location,create=False):
    path=Path(location['folder'])
    if target(path,location['external'])!=location:
        reject('Disk nebo složka archivu se změnily.')
    flags=os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW
    with ExitStack() as stack:
        parent=os.open(path,flags)
        stack.callback(os.close,parent)
        if os.fstat(parent).st_ino!=location['inode'] or (location['external'] and
                _volume_uuid(parent)!=location['volume']):
            reject()
        name='Samantha-WhatsApp'
        if create:
            try:
                os.mkdir(name,0o700,dir_fd=parent)
            except FileExistsError:
                pass
        fd=os.open(name,flags,dir_fd=parent)
        stack.callback(os.close,fd)
        info=os.fstat(fd)
        if info.st_uid!=os.getuid() or info.st_mode & 0o077 or info.st_dev!=os.fstat(parent).st_dev:
            reject('Složka médií musí být soukromá a patřit přihlášenému uživateli.')
        yield fd


def _valid(info,size):
    return (stat.S_ISREG(info.st_mode) and info.st_uid==os.getuid() and info.st_nlink==1
            and not info.st_mode & 0o077 and not _dataless(info) and info.st_size==size)


def _candidate(row):
    """Only ctime may drift. A candidate alone is not evidence of availability."""
    if not isinstance(row.get('sha'),str) or not re.fullmatch('[a-f0-9]{64}',row['sha']):
        return None
    expected=row.get('signature')
    if (not isinstance(expected,list) or len(expected)!=5 or any(type(v) is not int for v in expected)
            or type(row.get('size')) is not int or row['size']<=0):
        return None
    try:
        with _directory(row['location']) as folder:
            info=os.stat(row['sha'],dir_fd=folder,follow_symlinks=False)
            # st_dev may change on re-mount. The volume UUID and folder inode are pinned above.
            offset=1 if row['location']['external'] else 0
            if _valid(info,row['size']) and list(stamp(info))[offset:4]==expected[offset:4]:
                return stamp(info)
    except (ValueError,OSError,KeyError,TypeError):
        pass
    return None


def _matches(raw,row,signature):
    info=os.fstat(raw.fileno())
    return (_valid(info,row['size']) and stamp(info)==signature and _candidate(row)==signature)


@contextmanager
def _checked_bytes(row,signature):
    with _directory(row['location']) as folder:
        fd=os.open(row['sha'],os.O_RDONLY|os.O_NONBLOCK|os.O_NOFOLLOW,dir_fd=folder)
        with os.fdopen(fd,'rb') as raw:
            info=os.fstat(fd)
            if (not _valid(info,row['size']) or stamp(info)!=signature
                    or digest(raw,row['size'])!=row['sha'] or not _matches(raw,row,signature)):
                raise ConnectorError('MEDIA_CHANGED','Obsah souboru se změnil.')
            raw.seek(0)
            yield raw


@lru_cache(maxsize=16384)
def _verify_drift(location,sha,signature):
    """Cache successful proofs only, never bytes. A new ctime is a new key."""
    row=dict(location=dict(location),sha=sha,signature=list(signature),size=signature[2])
    with _checked_bytes(row,signature):
        pass


def available(row):
    signature=_candidate(row)
    if not signature or signature[4]==row['signature'][4]:
        return signature
    try:
        _verify_drift(tuple(sorted(row['location'].items())),row['sha'],signature)
    except (ValueError,OSError,TypeError):
        return None
    return signature


@contextmanager
def original(row):
    # Never use the availability cache to release file contents.
    signature=_candidate(row)
    if not signature:
        raise ConnectorError('MEDIA_CHANGED','Originál není dostupný na ověřeném disku.')
    with _checked_bytes(row,signature) as raw:
        yield raw
        if not _matches(raw,row,signature):
            raise ConnectorError('MEDIA_CHANGED','Soubor se změnil při čtení.')


def _probe(raw,mime):
    # No playlists, sidecar URLs, free-form filenames or metadata dumps.
    fmt={'video/mp4':'mov','video/quicktime':'mov','audio/mp4':'mov',
         'audio/ogg':'ogg','audio/mpeg':'mp3','audio/wav':'wav'}.get(mime)
    if not fmt:
        return {}
    exe=next((str(Path(p)/'ffprobe') for p in ('/opt/homebrew/bin','/usr/local/bin','/usr/bin')
              if os.access(Path(p)/'ffprobe',os.X_OK)),None)
    if not exe:
        return {}
    fd=raw.fileno()
    cmd=[exe,'-v','error','-max_alloc','67108864','-protocol_whitelist','fd','-f',fmt]
    if fmt=='mov':
        cmd+=['-enable_drefs','0','-use_absolute_path','0']
    cmd+=['-fd',str(fd),'-i','fd:','-show_entries','format=duration:format_tags=creation_time','-of','json']
    run=subprocess.run(cmd,stdin=subprocess.DEVNULL,stderr=subprocess.DEVNULL,stdout=subprocess.PIPE,
                       pass_fds=(fd,),env={'PATH':'/usr/bin:/bin'},timeout=5,check=True)
    info=json.loads(run.stdout)['format']
    result={}
    if 'duration' in info:
        duration=float(info['duration'])
        if math.isfinite(duration) and 0<duration<=86400:
            result['duration']=duration
    # Container creation can mean transcoding or editing. It is not capture time.
    created=info.get('tags',{}).get('creation_time','')
    if re.fullmatch('[0-9TZ.:+ -]{10,40}',created):
        result['container_created']=created
    return result


def metadata(raw,mime):
    try:
        if mime.startswith('image/'):
            with Image.open(raw,formats=('JPEG','PNG','WEBP','HEIF','TIFF')) as image:
                result={'width':image.width,'height':image.height}
                exif=image.getexif()
                when=exif.get_ifd(34665).get(36867) or exif.get(36867)
                if isinstance(when,str) and re.fullmatch(r'\d{4}:\d\d:\d\d \d\d:\d\d:\d\d',when):
                    result['captured_at']=when[:10].replace(':','-')+'T'+when[11:]
                return result
        return _probe(raw,mime)
    except (ValueError,TypeError,OSError,KeyError,Image.DecompressionBombError,subprocess.SubprocessError):
        return {}


def retain(location,open_entry,key,size,sha,mime):
    """The final filename is a digest, never an archive member name. Never overwrite."""
    with _directory(location,create=True) as folder:
        try:
            fd=os.open(sha,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=folder)
        except FileExistsError:
            pass
        else:
            h=hashlib.sha256()
            count=0
            with os.fdopen(fd,'wb') as out,open_entry(key) as source:
                while chunk:=source.read(MIB):
                    count+=len(chunk)
                    if count>size:
                        reject()
                    h.update(chunk)
                    out.write(chunk)
                out.flush()
                os.fsync(out.fileno())
                if count!=size or h.hexdigest()!=sha:
                    reject('Příloha se během ukládání změnila.')
        info=os.stat(sha,dir_fd=folder,follow_symlinks=False)
        if not _valid(info,size):
            reject('Cíl archivu obsahuje neověřitelný soubor.')
        row=dict(location=location,sha=sha,signature=list(stamp(info)),size=size)
        with original(row) as raw:
            row.update(metadata(raw,mime))
        return row
