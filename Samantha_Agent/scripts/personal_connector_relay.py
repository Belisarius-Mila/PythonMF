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
from app.personal_connector_import import cleanup
from app.file_persistence import exclusive_file_lock, FileLockTimeoutError
from app.personal_connector_worker import RelayCredentials,RelayClient,ConnectorWorker,start_pairing


def serve(connector, credentials, *, once=False):
    # Keep a process-wide lock even between polls, including retries after sleep.
    # Worker.once separately locks each transaction against older clients.
    with exclusive_file_lock(connector.private_root / 'relay-process', timeout=0):
        cleanup(connector)
        while not once and not connector.status()['enabled']:
            time.sleep(10)
            cleanup(connector)
        worker = ConnectorWorker(RelayClient(credentials.load()), connector)
        if once:
            print(json.dumps(worker.once(), ensure_ascii=False))
            return 0
        next_heartbeat = 0
        while True:
            try:
                due = time.monotonic() >= next_heartbeat
                result = worker.once(heartbeat=due)
                if due:
                    next_heartbeat = time.monotonic() + 29
                if result['processed'] or due:
                    print(json.dumps(result, ensure_ascii=False), flush=True)
                while time.monotonic() < next_heartbeat:
                    time.sleep(4)
                    if {'search_whatsapp', 'import_chatgpt_file'}.intersection(connector.status()['capabilities']):
                        break
            except ConnectorError as exc:
                print(json.dumps({'error':exc.code}),flush=True)
                next_heartbeat = 0
                time.sleep(30)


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
        if args.action=='pair-status':
            value=credentials.load();client=RelayClient(value)
            print(json.dumps(client.call('pair/status',{'agent_id':value['agent_id'],'secret':value['agent_secret']})));return 0
        if args.action=='run' and not args.confirmed:
            raise ConnectorError('CONFIRMATION_REQUIRED','Spuštění vyžaduje --confirmed.')
        from app.personal_connector import PersonalConnector
        return serve(PersonalConnector(), credentials, once=args.action=='once')
    except FileLockTimeoutError:
        print(json.dumps({'error':'BUSY'}))
        return 1
    except ConnectorError as exc:
        print(json.dumps({'error':exc.code,'message':str(exc)},ensure_ascii=False));return 1
    except KeyboardInterrupt:return 0


if __name__=='__main__':raise SystemExit(main())
