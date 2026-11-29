#!/usr/bin/env python3
"""Registered local P0 runner; never an HTTP endpoint or scheduled operation."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.photo_search_pilot import PhotoSearchPilot


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=['build', 'status', 'authorize', 'search', 'sample', 'export', 'result'])
    parser.add_argument('--confirmed', action='store_true')
    parser.add_argument('--request-id')
    parser.add_argument('--query')
    parser.add_argument('--limit', type=int, default=20)
    parser.add_argument('--start')
    parser.add_argument('--end')
    parser.add_argument('--asset-ids-file', type=Path)
    parser.add_argument('--allow-cloud', action='store_true')
    args = parser.parse_args()
    pilot = PhotoSearchPilot()
    if args.operation == 'build': result = pilot.build(confirmed=args.confirmed)
    elif args.operation == 'result': result = pilot.result(args.request_id)
    else:
        fields = {}
        if args.operation == 'search': fields = {'query': args.query, 'limit': args.limit}
        if args.operation == 'sample': fields = {'start': args.start, 'end': args.end, 'limit': args.limit}
        if args.operation == 'export': fields = {'asset_ids': json.loads(args.asset_ids_file.read_text()), 'allow_cloud': args.allow_cloud}
        result = pilot.request(args.operation, confirmed=args.confirmed, request_id=args.request_id, **fields)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__': main()
