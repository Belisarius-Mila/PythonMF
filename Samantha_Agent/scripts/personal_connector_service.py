#!/usr/bin/env python3
"""Install only the user's Samantha relay. No pairing, grant changes or message reads."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import plistlib
import re
import sqlite3
import subprocess
import sys
import time

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
from app.file_persistence import atomic_create_bytes, exclusive_file_lock
from app.personal_connector import PersonalConnector

LABEL = 'com.miloslavfalta.samantha.personal-connector'
CONFIRMATION = 'Potvrzuji globální brzdu: rozumím riziku a chci pokračovat.'


def definition():
    return {
        'Label': LABEL,
        'ProgramArguments': [str(PROJECT / '.venv/bin/python'), '-I', '-B',
                             str(PROJECT / 'scripts/personal_connector_relay.py'), 'run', '--confirmed'],
        'WorkingDirectory': str(PROJECT),
        'RunAtLoad': True,
        'KeepAlive': True,
        'ThrottleInterval': 20,
        'ProcessType': 'Background',
        'EnvironmentVariables': {'PATH': '/usr/bin:/bin:/usr/sbin:/sbin', 'TZ': 'Europe/Prague'},
        # No text, request IDs or tracebacks in login logs. Pairing stays in Keychain.
        'StandardOutPath': '/dev/null',
        'StandardErrorPath': '/dev/null',
    }


class RelayService:
    def __init__(self, *, connector=None, agents=None, runner=subprocess.run):
        self.connector = connector or PersonalConnector()
        self.target = (agents or Path.home() / 'Library/LaunchAgents') / (LABEL + '.plist')
        self.domain = f'gui/{os.getuid()}'
        self.job = self.domain + '/' + LABEL
        self.runner = runner

    def _ctl(self, *args):
        return self.runner(['/bin/launchctl', *args], text=True, capture_output=True, timeout=15, check=False)

    def status(self):
        target = self.target
        if target.is_symlink() or target.parent.resolve() != target.parent:
            raise ValueError('Odkaz místo LaunchAgentu není povolen.')
        installed = target.exists()
        if installed and (not target.is_file() or target.stat().st_uid != os.getuid()
                          or target.stat().st_mode & 0o022 or target.read_bytes() != plistlib.dumps(definition())):
            raise ValueError('Pod stejným názvem je jiné nastavení. Zachováno beze změny.')
        result = self._ctl('print', self.job)
        loaded = result.returncode == 0
        if not loaded and result.returncode != 113:
            raise RuntimeError('Nelze ověřit stav uživatelské služby.')
        pid = None
        if loaded:
            lines = [line.strip() for line in result.stdout.splitlines()]
            args = definition()['ProgramArguments']
            if (not installed or f'path = {target}' not in lines or f'program = {args[0]}' not in lines
                    or 'arguments = {' not in lines):
                raise ValueError('Identita spuštěné služby nesouhlasí.')
            start = lines.index('arguments = {') + 1
            if lines[start:start+len(args)+1] != args + ['}']:
                raise ValueError('Argumenty služby nesouhlasí.')
            match = re.search(r'^\s*pid = (\d+)\s*$', result.stdout, re.M)
            if match and 'state = running' in lines:
                pid = int(match.group(1))
        online = False
        if pid and self.connector.database.exists():
            with self.connector._db() as db:
                if db.execute("SELECT 1 FROM sqlite_master WHERE name='pc_relay_state'").fetchone():
                    row = db.execute('SELECT body FROM pc_relay_state WHERE singleton=1').fetchone()
                    recorded = json.loads(row[0]) if row else {}
                    config = self.connector._config(db)
                    online = bool(config['enabled'] and recorded.get('pid') == pid
                                  and recorded.get('generation') == config['generation']
                                  and 0 <= self.connector.clock() - recorded.get('last_success', 0) < 90)
        return {'installed': installed, 'loaded': loaded, 'pid': pid, 'online': online}

    def install(self, confirmation):
        if confirmation != CONFIRMATION:
            raise ValueError('Instalace vyžaduje přesnou větu globální brzdy.')
        if not self.connector.status()['enabled']:
            raise ValueError('Konektor je vypnutý. Služba oprávnění nezmění.')
        with exclusive_file_lock(self.connector.private_root / 'relay-install', timeout=0):
            before = self.status()
            if before['loaded']:
                return before
            if not (PROJECT / '.venv/bin/python').is_file():
                raise RuntimeError('Chybí projektový Python.')
            disabled = self._ctl('print-disabled', self.domain)
            if disabled.returncode or re.search(r'"' + re.escape(LABEL) + r'"\s*=>\s*disabled', disabled.stdout):
                raise RuntimeError('Nelze potvrdit povolení služby v macOS.')
            with exclusive_file_lock(self.connector.private_root / 'relay-process', timeout=0):
                if not before['installed']:
                    atomic_create_bytes(self.target, plistlib.dumps(definition()))
            # One request only. On timeout inspect the actual job, never force reload.
            try:
                self._ctl('bootstrap', self.domain, str(self.target))
            except subprocess.TimeoutExpired:
                pass
            current = self.status()
            if not current['loaded']:
                raise RuntimeError('Zavedení služby není potvrzené. Ověř její stav.')
            return current


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('status', 'install'))
    parser.add_argument('--confirmation', default='')
    args = parser.parse_args()
    try:
        service = RelayService()
        state = service.status() if args.action == 'status' else service.install(args.confirmation)
        if args.action == 'install':
            end = time.monotonic() + 40
            while not state['online'] and time.monotonic() < end:
                time.sleep(1)
                state = service.status()
        print(json.dumps(state))
        return 0 if args.action == 'status' or state['online'] else 2
    except (OSError, sqlite3.Error, subprocess.SubprocessError, ValueError, RuntimeError) as exc:
        print(json.dumps({'error': type(exc).__name__, 'message': str(exc)}, ensure_ascii=False))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
