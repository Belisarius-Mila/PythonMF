"""One explicitly approved test-data cleanup; no Photos, models or directory deletion."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import stat

from app.file_persistence import atomic_write_json,exclusive_file_lock

PROJECT=Path(__file__).resolve().parents[1]
ROOT=PROJECT/'data/private/photos_test_cleanup_20261130'
EXPECTED_DIGEST='636b8f7f1f73316a249c845cb95c9c05af73159222bdf46e93028ada0fe35b01'
CONFIRMATION='Potvrzuji globální brzdu: rozumím riziku a chci pokračovat.'


def digest(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def validate_file(entry):
    path=Path(entry['path'])
    if not path.is_absolute() or path!=path.resolve():raise ValueError('Změnila se cesta testovacího souboru.')
    info=path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink!=1:raise ValueError('Testovací soubor není jednoznačný běžný soubor.')
    expected=(entry['device'],entry['inode'],entry['bytes'],entry['mtime_ns'])
    if (info.st_dev,info.st_ino,info.st_size,info.st_mtime_ns)!=expected:raise ValueError('Testovací soubor se od přípravy změnil.')
    if hashlib.sha256(path.read_bytes()).hexdigest()!=entry['sha256']:raise ValueError('Změnil se obsah testovacího souboru.')
    return path


def apply(*,manifest_digest,confirmation):
    if confirmation!=CONFIRMATION or manifest_digest!=EXPECTED_DIGEST:raise ValueError('Chybí přesné potvrzení připraveného úklidu.')
    if ROOT!=ROOT.resolve():raise ValueError('Neplatná cesta účtenky úklidu.')
    with exclusive_file_lock(ROOT/'execution',timeout=0):
        manifest_path=ROOT/'manifest.json';receipt_path=ROOT/'receipt.json'
        if manifest_path.is_symlink() or receipt_path.is_symlink():raise ValueError('Neplatný soubor úklidu.')
        plan=json.loads(manifest_path.read_text())
        if digest(plan)!=EXPECTED_DIGEST or len(plan['files'])!=plan['count']:raise ValueError('Připravený seznam úklidu se změnil.')
        receipt=json.loads(receipt_path.read_text()) if receipt_path.exists() else {'manifest_digest':manifest_digest,'status':'prepared','deleted':[],'intent':None}
        if receipt['manifest_digest']!=manifest_digest:raise ValueError('Účtenka patří jinému úklidu.')
        if receipt['status']=='done':return receipt
        deleted=set(receipt['deleted'])
        allowed={x['path'] for x in plan['files']}
        if not deleted.issubset(allowed) or receipt.get('intent') is not None and receipt['intent'] not in allowed:raise ValueError('Neplatný průběh úklidu.')
        # Validate every remaining file before deleting anything. The one original
        # durable unlink intent may have completed before a process interruption.
        for entry in plan['files']:
            if entry['path'] in deleted:continue
            path=Path(entry['path'])
            if not path.exists() and not path.is_symlink() and receipt.get('intent')==entry['path']:continue
            validate_file(entry)
        for entry in plan['files']:
            if entry['path'] in deleted:continue
            path=Path(entry['path'])
            if path.exists() or path.is_symlink():
                validate_file(entry)
                receipt.update(status='deleting',intent=entry['path']);atomic_write_json(receipt_path,receipt)
                # No recursive operations, no globs, no directories, no originals.
                path.unlink()
            deleted.add(entry['path']);receipt.update(deleted=sorted(deleted),intent=None)
            atomic_write_json(receipt_path,receipt)
        receipt.update(status='done',deleted_count=len(deleted),deleted_bytes=plan['bytes'],
                       paid_calls=0,captioning_started=False,stop_after_cleanup=True)
        atomic_write_json(receipt_path,receipt)
        return receipt


def status():
    path=ROOT/'receipt.json'
    if path.is_symlink():raise ValueError('Neplatná účtenka úklidu.')
    return json.loads(path.read_text()) if path.exists() else {'status':'awaiting_exact_confirmation','deleted_count':0}
