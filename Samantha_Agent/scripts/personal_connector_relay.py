#!/usr/bin/env python3
"""Explicit interactive pairing / foreground worker, never automatic installation."""
import argparse
import getpass
import json
from pathlib import Path
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.personal_connector import ConnectorError
from app.personal_connector_worker import RelayCredentials,RelayClient,ConnectorWorker,start_pairing


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['pair','pair-status','once','run'])
    p.add_argument('--confirmed',action='store_true',help='Explicitly approve local connection / Keychain setup.')
    args=p.parse_args()
    try:
        credentials=RelayCredentials()
        if args.action=='pair':
            if not args.confirmed:raise ConnectorError('CONFIRMATION_REQUIRED','Párování vyžaduje --confirmed; ukládá připojení do Klíčenky.')
            result=start_pairing(getpass.getpass('Soukromý servisní údaj existujícího Sites (skrytě): '),credentials=credentials)
            print(json.dumps(result,ensure_ascii=False));return 0
        value=credentials.load();client=RelayClient(value)
        if args.action=='pair-status':
            print(json.dumps(client.call('pair/status',{'agent_id':value['agent_id'],'secret':value['agent_secret']})));return 0
        worker=ConnectorWorker(client)
        if args.action=='once':print(json.dumps(worker.once(),ensure_ascii=False));return 0
        if not args.confirmed:raise ConnectorError('CONFIRMATION_REQUIRED','Spuštění popředí vyžaduje --confirmed. Služba se neinstaluje.')
        next_heartbeat = 0
        while True:
            try:
                due = time.monotonic() >= next_heartbeat
                result = worker.once(heartbeat=due)
                if due:
                    next_heartbeat = time.monotonic() + 29
                if result['processed'] or due:
                    print(json.dumps(result, ensure_ascii=False), flush=True)
                # Check the grant locally between heartbeats. Only poll the relay
                # more frequently while search is in use.
                while time.monotonic() < next_heartbeat:
                    time.sleep(4)
                    if 'search_whatsapp' in worker.connector.status()['capabilities']:
                        break
            except ConnectorError as exc:
                print(json.dumps({'error':exc.code}),flush=True)
                next_heartbeat = 0
                time.sleep(30)
    except ConnectorError as exc:
        print(json.dumps({'error':exc.code,'message':str(exc)},ensure_ascii=False));return 1
    except KeyboardInterrupt:return 0


if __name__=='__main__':raise SystemExit(main())
