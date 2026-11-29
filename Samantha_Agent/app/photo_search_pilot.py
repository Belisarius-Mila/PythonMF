"""Explicit, bounded macOS Photos P0. No HTTP endpoint, AI, or library writes."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import plistlib
import shutil
import subprocess
import time
from uuid import UUID, uuid4

from app.file_persistence import atomic_write_json, exclusive_file_lock

PROJECT = Path(__file__).resolve().parents[1]
SOURCE = PROJECT / 'scripts/photo_search_pilot.swift'
ROOT = Path.home() / 'Library/Application Support/SamanthaPhotoSearchPilot'
BUNDLE = 'com.samantha.photo-search-pilot'


class PhotoPilotError(ValueError):
    pass


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def validate(payload):
    if not isinstance(payload, dict) or type(payload.get('schema')) is not int or payload['schema'] != 1:
        raise PhotoPilotError('Neplatná žádost.')
    try:
        if str(UUID(payload['request_id'])) != payload['request_id']:
            raise ValueError()
    except (ValueError, KeyError, TypeError, AttributeError):
        raise PhotoPilotError('Neplatné ID.') from None
    op = payload.get('operation')
    common = {'schema', 'operation', 'request_id'}
    extras = {'status': set(), 'authorize': set(), 'sample': {'limit', 'start', 'end'},
              'search': {'query', 'limit'}, 'export': {'asset_ids', 'allow_cloud'}}
    if not isinstance(op, str) or op not in extras or set(payload) != common | extras[op]:
        raise PhotoPilotError('Nepovolená operace nebo pole.')
    if op in {'search', 'sample'}:
        n = payload['limit']
        if type(n) is not int or not 1 <= n <= 100:
            raise PhotoPilotError('Limit musí být 1 až 100.')
    if op == 'search':
        text = payload['query']
        if not isinstance(text, str) or not text.strip() or len(text) > 200 or any(ord(c) < 32 or ord(c) == 127 for c in text):
            raise PhotoPilotError('Neplatný dotaz.')
    if op == 'sample':
        try:
            a, b = (datetime.fromisoformat(payload[k].replace('Z', '+00:00')) for k in ('start', 'end'))
            if a.tzinfo is None or b.tzinfo is None or not 0 < (b-a).total_seconds() <= 366*86400:
                raise ValueError()
        except (TypeError, AttributeError, ValueError):
            raise PhotoPilotError('Neplatný časový interval.') from None
    if op == 'export':
        ids = payload['asset_ids']
        if (not isinstance(ids, list) or not 1 <= len(ids) <= 20 or
                any(not isinstance(x, str) or not 1 <= len(x) <= 256 for x in ids) or
                len(set(ids)) != len(ids) or type(payload['allow_cloud']) is not bool):
            raise PhotoPilotError('Neplatný omezený export.')
    return payload


class PhotoSearchPilot:
    def __init__(self, root=ROOT, *, runner=subprocess.run):
        root = Path(root).absolute()
        if root != root.resolve():
            raise PhotoPilotError('Soukromý kořen nesmí obsahovat symlink.')
        self.root, self.runner = root, runner

    def safe(self, path):
        path = Path(path).absolute()
        if not path.is_relative_to(self.root) or path != path.resolve():
            raise PhotoPilotError('Neplatná soukromá cesta.')
        return path

    def command(self, args, timeout=180):
        result = self.runner(list(map(str, args)), capture_output=True, text=True, timeout=timeout)
        if result.returncode:
            # Never relay arbitrary private native/AppleEvent stderr to shared logs.
            raise PhotoPilotError(f'Nativní krok selhal ({Path(args[0]).name}, {result.returncode}).')
        return result.stdout

    def build(self, *, confirmed=False):
        if confirmed is not True:
            raise PhotoPilotError('Sestavení vyžaduje schválený vývojový krok.')
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        with exclusive_file_lock(self.root/'build', timeout=0):
            manifest = self.safe(self.root/'build.json')
            if manifest.exists():
                self.build_info(check_source=False)
                old = json.loads(manifest.read_text())
                if old['source_sha256'] == digest(SOURCE):
                    return {'built': True, 'reused': True}
                # An explicit rebuild preserves old proof; no TCC reset or quota reset.
                archive = self.safe(self.root/'build_history'/str(uuid4()))
                archive.mkdir(parents=True, mode=0o700)
                for src in [manifest, Path(old['binary']), Path(old['app'])/'Contents/Info.plist', self.root/'entitlements.plist']:
                    shutil.copyfile(self.safe(src), archive/src.name)
            app = self.safe(self.root/'SamanthaPhotoSearchPilot.app')
            binary = self.safe(app/'Contents/MacOS/PhotoSearchPilot')
            binary.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            info = self.safe(app/'Contents/Info.plist')
            info.write_bytes(plistlib.dumps({'CFBundleIdentifier': BUNDLE,
                'CFBundleName': 'Samantha Photo Search Pilot', 'CFBundleExecutable': binary.name,
                'CFBundlePackageType': 'APPL', 'CFBundleVersion': '1', 'LSUIElement': True,
                'LSMinimumSystemVersion': '14.0', 'SamanthaPhotoPilotRoot': str(self.root),
                'NSPhotoLibraryUsageDescription': 'Samantha vyzkouší čtení nejvýše 100 snímků a 20 malých kopií. Fotky nebude měnit ani mazat.',
                'NSAppleEventsUsageDescription': 'Samantha použije vyhledávání aplikace Fotky pro tři dohodnuté dotazy. Originály nemění.'}))
            entitlement = self.safe(self.root/'entitlements.plist')
            entitlement.write_bytes(plistlib.dumps({'com.apple.security.personal-information.photos-library': True,
                                                    'com.apple.security.automation.apple-events': True}))
            self.command(['/usr/bin/xcrun', 'swiftc', '-swift-version', '5', SOURCE,
                          '-framework', 'AppKit', '-framework', 'Photos', '-framework', 'CryptoKit', '-o', binary])
            self.command(['/usr/bin/codesign', '--force', '--sign', '-', '--entitlements', entitlement, app])
            self.command(['/usr/bin/codesign', '--verify', '--deep', '--strict', app])
            result = json.loads(self.command([binary, '--self-test']))
            if result != {'self_test': True, 'checks': 14, 'library_accessed': False}:
                raise PhotoPilotError('Nativní zkouška neprošla.')
            atomic_write_json(manifest, {'app': str(app), 'binary': str(binary),
                'source_sha256': digest(SOURCE), 'binary_sha256': digest(binary),
                'info_sha256': digest(info), 'entitlements_sha256': digest(entitlement)})
            return {'built': True, 'reused': False, 'self_test_checks': result['checks']}

    def build_info(self, *, check_source=True):
        path = self.safe(self.root/'build.json')
        info = json.loads(path.read_text())
        app, binary = self.safe(info['app']), self.safe(info['binary'])
        checks = [(binary, 'binary_sha256'),
                          (self.safe(app/'Contents/Info.plist'), 'info_sha256'),
                          (self.safe(self.root/'entitlements.plist'), 'entitlements_sha256')]
        if check_source: checks.append((SOURCE, 'source_sha256'))
        for path, key in checks:
            if digest(path) != info[key]:
                raise PhotoPilotError('Sestavený pomocník nebo zdroj se změnil.')
        return app, binary

    def request(self, operation, *, confirmed=False, request_id=None, **values):
        if confirmed is not True:
            raise PhotoPilotError('Spuštění vyžaduje potvrzený krok.')
        payload = validate({'schema': 1, 'request_id': request_id or str(uuid4()), 'operation': operation, **values})
        app, _ = self.build_info()
        directory = self.safe(self.root/'requests'/payload['request_id'])
        with exclusive_file_lock(self.root/'submit', timeout=0):
            path = directory/'request.json'
            if directory.exists():
                if json.loads(self.safe(path).read_text()) != payload:
                    raise PhotoPilotError('Původní žádost má jiný obsah.')
                return self.result(payload['request_id'])
            directory.mkdir(parents=True, mode=0o700)
            atomic_write_json(path, payload)
            # Durable submission precedes launch. Any uncertain launch is read-only recovered.
            atomic_write_json(directory/'submission.json', {'state': 'launching', 'at': datetime.now(timezone.utc).isoformat()})
            self.command(['/usr/bin/open', '-n', '-a', app, '--args', path], timeout=15)
        return self.result(payload['request_id'])

    def result(self, request_id):
        try:
            if str(UUID(request_id)) != request_id: raise ValueError()
        except (ValueError, TypeError, AttributeError):
            raise PhotoPilotError('Neplatné ID výsledku.') from None
        directory = self.safe(self.root/'requests'/request_id)
        request = validate(json.loads(self.safe(directory/'request.json').read_text()))
        path = self.safe(directory/'response.json')
        if not path.exists():
            return {'request_id': request_id, 'status': 'pending', 'library_writes': False}
        if path.stat().st_size > 1_000_000: raise PhotoPilotError('Výsledek je příliš velký.')
        value = json.loads(path.read_text())
        if (value.get('schema') != 1 or value.get('request_id') != request_id or
                value.get('operation') != request['operation'] or value.get('bundle_identifier') != BUNDLE or
                value.get('library_writes') is not False):
            raise PhotoPilotError('Výsledek neodpovídá původní žádosti.')
        # Full metadata stays in private response.json. CLI output is a safe receipt.
        result = {k: value[k] for k in ('request_id', 'status', 'authorization', 'library_writes',
            'returned', 'metadata_budget_used', 'copy_budget_used', 'error_domain', 'error_code') if k in value}
        result['response_path'] = str(path)
        return result
