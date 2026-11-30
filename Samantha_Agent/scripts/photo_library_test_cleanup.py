#!/usr/bin/env python3
"""Execute only the frozen, explicitly confirmed Photos test-data plan."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.photo_library_test_cleanup import apply,status

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['status','apply'])
    parser.add_argument('--manifest-digest');parser.add_argument('--confirmation');args=parser.parse_args()
    result=status() if args.action=='status' else apply(manifest_digest=args.manifest_digest,confirmation=args.confirmation)
    print(json.dumps({k:result.get(k) for k in ['status','deleted_count','deleted_bytes','paid_calls','stop_after_cleanup']}))
