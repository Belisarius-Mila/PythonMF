"""One local, explicitly authorized move of an unanalysed single-chat archive.

No HTTP or relay entry point. Keep the existing connector, its grants and the
live WhatsApp store in place. Never copy across devices or overwrite a target.
"""
import ctypes
import json
import os
import stat
import sys
from types import SimpleNamespace

from app import personal_connector_archive as archive
from app.personal_connector_archive_files import local_home, original, target
from app.personal_connector_export import digest, reject, stamp
from app.personal_connector_whatsapp import encoded, fingerprint

CONFIRMATION='Potvrzuji globální brzdu: rozumím riziku a chci pokračovat.'
DATABASE='whatsapp-history.sqlite3'
MEDIA='Samantha-WhatsApp'


def _require(ok):
    if not ok:
        reject('Archiv neodpovídá ověřenému přesunu. Zkontroluj zdroj, cíl a oprávnění.')


def _rename_new(source,destination):
    # macOS RENAME_EXCL closes the race between the check and the move.
    _require(sys.platform=='darwin' and not os.path.lexists(destination))
    rename=ctypes.CDLL(None,use_errno=True).renamex_np
    rename.argtypes=[ctypes.c_char_p,ctypes.c_char_p,ctypes.c_uint]
    rename.restype=ctypes.c_int
    if rename(os.fsencode(source),os.fsencode(destination),4):
        error=ctypes.get_errno()
        raise OSError(error,os.strerror(error))


def _database(path):
    _require(not any(os.path.lexists(str(path)+s) for s in ('-wal','-shm','-journal')))
    with os.fdopen(os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK),'rb') as raw:
        info=os.fstat(raw.fileno())
        _require(stat.S_ISREG(info.st_mode) and info.st_nlink==1 and info.st_uid==os.getuid()
                 and not info.st_mode & 0o077)
        sha=digest(raw,info.st_size)
        _require(stamp(info)==stamp(os.fstat(raw.fileno()))==stamp(path.lstat()))
        return stamp(info)[:4],sha


def _inventory(root,grant):
    view=SimpleNamespace(private_root=root,archive_root=root)
    location=target(root,False)
    text=archive.scope(grant,False)
    media=archive.scope(grant,True)
    files={}
    with archive._archive(view) as db:
        _require(db is not None and db.execute('PRAGMA integrity_check').fetchall()==[('ok',)])
        _require(not db.execute('SELECT 1 FROM features LIMIT 1').fetchone())
        _require({r[0] for r in db.execute('SELECT DISTINCT channel FROM imports')}=={text})
        count=0
        for ident,channel,data in db.execute('SELECT id,channel,data FROM items'):
            row=json.loads(data)
            _require(channel==(text if row['kind']=='text' else media))
            count+=1
            if row.get('sha'):
                _require(channel==media and row.get('location')==location)
                files[ident]=row
    return count,files


def _verified(root,files):
    location=target(root,False)
    contents={}
    directory=root/MEDIA
    info=directory.lstat()
    _require(stat.S_ISDIR(info.st_mode) and info.st_uid==os.getuid() and not info.st_mode & 0o077
             and info.st_dev==root.stat().st_dev and set(os.listdir(directory))=={r['sha'] for r in files.values()})
    for row in files.values():
        sha=row['sha']
        if sha not in contents:
            current=list(stamp((directory/sha).lstat()))
            _require(current[:4]==row['signature'][:4])
            # Only ctime may have drifted. Re-open by descriptor and verify
            # the full stored SHA-256 before accepting a new signature.
            with original(dict(row,location=location,signature=current)):
                pass
            contents[sha]=current
        _require(contents[sha][:4]==row['signature'][:4] and contents[sha][2]==row['size'])
    return contents


def preview(connector,alias):
    source=connector.private_root
    dest=local_home(connector)
    _require(source!=dest and source.resolve()==source and not dest.exists())
    grant=archive.permitted(connector,alias)
    _require(grant.get('media_nonce'))
    identity=_database(source/DATABASE)
    count,files=_inventory(source,grant)
    signatures=_verified(source,files)
    _require(archive.permitted(connector,alias)==grant and _database(source/DATABASE)==identity)
    return dict(records=count,files=len(files),unique=len(signatures),
                digest=fingerprint([identity,archive.scope(grant,True),str(dest),(source/MEDIA).stat().st_ino]))


def move(connector,alias,expected,confirmation):
    """Revalidate the plan and all payloads on both sides. No automatic replay."""
    _require(confirmation==CONFIRMATION)
    with archive._IMPORT:
        grant=archive.permitted(connector,alias)
        _require(preview(connector,alias)==expected)
        source=connector.private_root
        dest=local_home(connector,create=True)
        _require(dest.stat().st_dev==source.stat().st_dev and not os.listdir(dest))
        identity=_database(source/DATABASE)
        count,files=_inventory(source,grant)
        _require(archive.permitted(connector,alias)==grant and _database(source/DATABASE)==identity)
        _require(fingerprint([identity,archive.scope(grant,True),str(dest),(source/MEDIA).stat().st_ino])
                 ==expected['digest'])
        _rename_new(source/DATABASE,dest/DATABASE)
        _require(_database(dest/DATABASE)==identity)
        _rename_new(source/MEDIA,dest/MEDIA)
        signatures=_verified(dest,files)
        _require(_database(dest/DATABASE)==identity and archive.permitted(connector,alias)==grant)
        location=target(dest,False)
        with archive._archive(connector,True) as db:
            for ident,row in files.items():
                updated=dict(row,signature=signatures[row['sha']],location=location)
                changed=db.execute('UPDATE items SET data=? WHERE id=? AND data=?',
                                   (encoded(updated),ident,encoded(row)))
                _require(changed.rowcount==1)
            _require(archive.permitted(connector,alias)==grant)
        _require(not any(os.path.lexists(source/n) for n in (MEDIA,DATABASE)))
        return dict(records=count,files=len(files),unique=len(signatures))
