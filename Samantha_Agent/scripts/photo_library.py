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
    p=argparse.ArgumentParser(); p.add_argument('action',choices=['build','status','authorize','vision-status','vision-probe','captions-prepare','captions-run','captions-status','captions-search','captions-verify','captions-index-setup','captions-index-benchmark']); p.add_argument('--confirmed',action='store_true'); args=p.parse_args()
    if args.action not in {'status','vision-status','captions-status','captions-search'} and not args.confirmed: p.error('Vyžaduje --confirmed v autorizovaném kroku.')
    if args.action=='build': result=NativePhotoBridge().build(confirmed=True)
    elif args.action=='vision-probe':
        from app.photo_library_vision import probe_photo_role
        result=probe_photo_role(confirmed=args.confirmed)
    elif args.action=='vision-status':
        from app.photo_library_vision import TerraDriver
        result={'enabled':True,'selection':TerraDriver().policy()}
    elif args.action.startswith('captions-'):
        if args.action=='captions-index-setup':
            from scripts.photo_library_caption_encoder import setup
            print(json.dumps(setup(confirmed=True)));return
        if args.action=='captions-index-benchmark':
            import subprocess
            subprocess.run([sys.executable,str(Path(__file__).with_name('photo_library_caption_benchmark.py')),'--confirmed'],check=True)
            return
        from app.photo_library_captions import CaptionPilot,prepare_from_paused_scan,caption_pilot_status,digest,ROOT
        from app.file_persistence import exclusive_file_lock
        if args.action=='captions-status':
            print(json.dumps(caption_pilot_status()));return
        pilot=CaptionPilot()
        if args.action=='captions-prepare':
            with exclusive_file_lock(ROOT/'current',timeout=0):
                if (ROOT/'current.json').exists():
                    current=json.loads((ROOT/'current.json').read_text());manifest=pilot.read(pilot.folder(current['id']),'manifest.json')
                else:
                    manifest=prepare_from_paused_scan(pilot);atomic_write_json(ROOT/'current.json',{'id':manifest['id'],'manifest_digest':digest(manifest)})
            result={'id':manifest['id'],'sample_count':len(manifest['snapshots']),'manifest_digest':digest(manifest),'paid_calls':0}
        else:
            current=json.loads((ROOT/'current.json').read_text());ident=current['id']
            if args.action=='captions-run':
                report=pilot.run(ident,approved_digest=current['manifest_digest'],confirmed=True)
                result={'id':ident,'status':report['status'],'caption_count':len(report['items']),'batches':report['batches']}
            elif args.action in {'captions-search','captions-verify'}:
                report=pilot.search(ident,'bílý pták',confirmed=True)
                if args.action=='captions-verify':report=pilot.verify(ident,'bílý pták',approved_search_digest=digest(report),confirmed=True)
                result={k:report[k] for k in ('status','seconds','credits','image_inputs') if k in report}
                result['candidate_count']=report.get('candidate_count',len(report.get('candidates',[])))
                result['uncertain_count']=report.get('remaining_uncertain_count',len(report.get('uncertain_candidates',[])))
                pilot.index_client.close()
            else:
                folder=pilot.folder(ident)
                report=pilot.read(folder,'report.json') if (folder/'report.json').exists() else {'status':'prepared','items':[]}
                result={'id':ident,'status':report['status'],'caption_count':len(report['items'])}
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
