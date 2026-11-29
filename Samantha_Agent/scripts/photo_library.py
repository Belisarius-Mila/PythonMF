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
    p=argparse.ArgumentParser(); p.add_argument('action',choices=['build','status','authorize']); p.add_argument('--confirmed',action='store_true'); args=p.parse_args()
    if args.action!='status' and not args.confirmed: p.error('Vyžaduje --confirmed v autorizovaném kroku.')
    if args.action=='build': result=NativePhotoBridge().build(confirmed=True)
    elif args.action=='authorize':
        bridge=NativePhotoBridge(); path=bridge.root/'initial_authorization.json'
        if path.exists(): ident=json.loads(path.read_text())['request_id']; value=bridge.result(ident)
        else:
            ident=str(uuid4()); atomic_write_json(path,{'request_id':ident}); value=bridge.submit('authorize',ident,{})
        result={'request_id':ident,'status':value.get('status') if value else 'pending','authorization':value.get('authorization') if value else 'pending'}
    else:
        bridge=NativePhotoBridge(); result={'built':(bridge.root/'build.json').exists()}
    print(json.dumps(result))


if __name__=='__main__': main()
