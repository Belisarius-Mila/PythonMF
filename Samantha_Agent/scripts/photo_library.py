#!/usr/bin/env python3
"""Local installation and macOS authorization for Cockpit Photos."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.file_persistence import atomic_write_json
from uuid import uuid4
from app.photo_library_native import NativePhotoBridge


def main():
    p=argparse.ArgumentParser(); p.add_argument('action',choices=['build','status','authorize','vision-status','vision-probe']); p.add_argument('--confirmed',action='store_true'); args=p.parse_args()
    if args.action not in {'status','vision-status'} and not args.confirmed: p.error('Vyžaduje --confirmed v autorizovaném kroku.')
    if args.action=='build': result=NativePhotoBridge().build(confirmed=True)
    elif args.action=='vision-probe':
        from app.photo_library_vision import probe_photo_role
        result=probe_photo_role(confirmed=args.confirmed)
    elif args.action=='vision-status':
        from app.photo_library_vision import TerraDriver
        result={'enabled':True,'selection':TerraDriver().policy()}
    elif args.action=='authorize':
        bridge=NativePhotoBridge(); bridge._build_info()
        build=json.loads((bridge.root/'build.json').read_text())
        folder=bridge.root/'authorization_builds'; folder.mkdir(exist_ok=True,mode=0o700)
        path=folder/(build['binary_sha256']+'.json')
        if path.exists(): ident=json.loads(path.read_text())['request_id']; value=bridge.result(ident)
        else:
            ident=str(uuid4()); atomic_write_json(path,{'request_id':ident}); value=bridge.submit('authorize',ident,{})
        result={'request_id':ident,'status':value.get('status') if value else 'pending','authorization':value.get('authorization') if value else 'pending'}
    else:
        bridge=NativePhotoBridge(); result={'built':(bridge.root/'build.json').exists()}
    print(json.dumps(result))


if __name__=='__main__': main()
