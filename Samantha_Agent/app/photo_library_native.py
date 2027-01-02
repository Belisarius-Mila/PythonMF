"""Owned native Photos bridge. Durable submission, no uncertain relaunch."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import plistlib
import shutil
import subprocess
import time
from uuid import UUID, uuid4

from app.file_persistence import FilePersistenceError, atomic_create_text, atomic_write_json, exclusive_file_lock

PROJECT = Path(__file__).resolve().parents[1]
SOURCE = PROJECT/'scripts/photo_library_bridge.swift'
NATIVE_ROOT = Path.home()/'Library/Application Support/SamanthaPhotoLibrary/native'
BUNDLE = 'com.samantha.photo-library'


class NativePhotoError(ValueError):
    pass


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def request_id(value):
    if not isinstance(value, str): raise NativePhotoError('Neplatná identita operace.')
    try:
        if str(UUID(value)) != value: raise ValueError()
    except ValueError: raise NativePhotoError('Neplatná identita operace.') from None
    return value


class NativePhotoBridge:
    def __init__(self, root=NATIVE_ROOT, *, runner=subprocess.run):
        self.root = Path(root).absolute()
        if self.root != self.root.resolve(): raise NativePhotoError('Neplatné soukromé úložiště.')
        self.runner = runner

    def safe(self, path):
        path = Path(path).absolute()
        if not path.is_relative_to(self.root) or path != path.resolve():
            raise NativePhotoError('Neplatná cesta fotografie.')
        return path

    def _run(self, args, timeout=180):
        r = self.runner(list(map(str, args)), capture_output=True, text=True, timeout=timeout)
        if r.returncode: raise NativePhotoError(f'Nativní krok selhal ({Path(args[0]).name}).')
        return r.stdout

    def build(self, *, confirmed=False):
        if confirmed is not True: raise NativePhotoError('Chybí potvrzený vývojový krok.')
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        with exclusive_file_lock(self.root/'build', timeout=0):
            manifest = self.safe(self.root/'build.json')
            if manifest.exists():
                old = json.loads(manifest.read_text()); self._build_info(check_source=False)
                if old['source_sha256'] == sha(SOURCE): return {'built': True, 'reused': True}
                archive = self.safe(self.root/'build_history'/str(uuid4()))
                archive.mkdir(parents=True, mode=0o700)
                for src in [manifest, Path(old['binary']), Path(old['app'])/'Contents/Info.plist', self.root/'entitlements.plist']:
                    shutil.copyfile(self.safe(src), archive/src.name)
            app = self.safe(self.root/'SamanthaPhotoLibrary.app')
            binary = self.safe(app/'Contents/MacOS/PhotoLibraryBridge')
            binary.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            info = self.safe(app/'Contents/Info.plist')
            info.write_bytes(plistlib.dumps({'CFBundleIdentifier': BUNDLE, 'CFBundleName': 'Samantha Fotografie',
                'CFBundleExecutable': binary.name, 'CFBundlePackageType': 'APPL', 'CFBundleVersion': '1',
                'LSUIElement': True, 'LSMinimumSystemVersion': '14.0', 'SamanthaPhotoRoot': str(self.root),
                'NSPhotoLibraryUsageDescription': 'Samantha vyhledá a připraví vybrané fotografie. V záložce Ke kontrole smaže označené originály po stisku tlačítka Smazat z iCloudu.',
                'NSAppleEventsUsageDescription': 'Samantha připraví aplikaci Fotky a použije její vyhledávání na tvůj dotaz.'}))
            ent = self.safe(self.root/'entitlements.plist')
            ent.write_bytes(plistlib.dumps({'com.apple.security.personal-information.photos-library': True,
                                           'com.apple.security.automation.apple-events': True}))
            self._run(['/usr/bin/xcrun','swiftc','-swift-version','5',SOURCE,'-framework','AppKit',
                       '-framework','Photos','-framework','CryptoKit','-o',binary])
            self._run(['/usr/bin/codesign','--force','--sign','-','--entitlements',ent,app])
            self._run(['/usr/bin/codesign','--verify','--deep','--strict',app])
            result = json.loads(self._run([binary,'--self-test']))
            if result.get('self_test') is not True or result.get('library_accessed') is not False:
                raise NativePhotoError('Nativní vlastní kontrola neprošla.')
            atomic_write_json(manifest, {'app':str(app),'binary':str(binary),'source_sha256':sha(SOURCE),
                'binary_sha256':sha(binary),'info_sha256':sha(info),'entitlements_sha256':sha(ent)})
            return {'built':True,'reused':False,'checks':result['checks']}

    def _build_info(self, *, check_source=True):
        value = json.loads(self.safe(self.root/'build.json').read_text())
        app, binary = self.safe(value['app']), self.safe(value['binary'])
        checks = [(binary,'binary_sha256'),(self.safe(app/'Contents/Info.plist'),'info_sha256'),
                  (self.safe(self.root/'entitlements.plist'),'entitlements_sha256')]
        if check_source: checks.append((SOURCE,'source_sha256'))
        if any(sha(p) != value[k] for p,k in checks): raise NativePhotoError('Pomocník se změnil; vyžaduje ověřené sestavení.')
        return app

    def submit(self, operation, ident, data):
        request_id(ident)
        if operation not in {'status','authorize','search','catalog','review_catalog','review_verify','preview','export','delete','verify_delete'}:
            raise NativePhotoError('Nepovolená operace Fotek.')
        if not isinstance(data,dict) or {'schema','operation','request_id'} & set(data):
            raise NativePhotoError('Nepovolená pole žádosti.')
        app = self._build_info()
        folder = self.safe(self.root/'requests'/ident)
        payload = {'schema':1,'operation':operation,'request_id':ident,**data}
        with exclusive_file_lock(self.root/'submit', timeout=0):
            if folder.exists():
                if json.loads(self.safe(folder/'request.json').read_text()) != payload:
                    raise NativePhotoError('Identita původní operace má jiný obsah.')
                return self.result(ident)
            folder.mkdir(parents=True, mode=0o700)
            atomic_write_json(folder/'request.json', payload)
            atomic_write_json(folder/'submission.json', {'submitted':True})
            if operation == 'search' and data.get('query'):
                self._run(['/usr/bin/open','-g','-b','com.apple.Photos'], timeout=15)
            self._run(['/usr/bin/open','-g','-n','-a',app,'--args',folder/'request.json'], timeout=15)
        return self.result(ident)

    def result(self, ident):
        request_id(ident)
        folder = self.safe(self.root/'requests'/ident)
        response = self.safe(folder/'response.json')
        if not response.exists(): return None
        if response.stat().st_size > 2*1024*1024: raise NativePhotoError('Nativní odpověď je příliš velká.')
        value = json.loads(response.read_text())
        request = json.loads(self.safe(folder/'request.json').read_text())
        if (value.get('schema') != 1 or value.get('request_id') != ident or
                value.get('operation') != request['operation'] or value.get('bundle_identifier') != BUNDLE or
                value.get('library_writes') is not (request['operation'] == 'delete')):
            raise NativePhotoError('Nativní odpověď nepatří původní žádosti.')
        return value

    def close_unstarted_delete(self, ident, request):
        """Claim the same exclusive start marker required by every native deletion."""
        folder = self.safe(self.root/'requests'/request_id(ident))
        submitted = self.safe(folder/'submission.json')
        if not submitted.is_file() or json.loads(submitted.read_text()) != {'submitted':True}:
            return False
        expected = {'schema':1,'request_id':ident,'operation':'delete',**request}
        if json.loads(self.safe(folder/'request.json').read_text()) != expected:
            raise NativePhotoError('Ověření neodpovídá původní žádosti o smazání.')
        if any(self.safe(folder/name).exists() for name in ('delete_attempt.json','response.json')):
            return False
        marker = self.safe(folder/'started.json')
        closed = {'started':False,'closed_unstarted':ident}
        try:
            atomic_create_text(marker, json.dumps(closed))
        except FilePersistenceError:
            # A native process may have just won the claim or still be writing it.
            if not marker.is_file():
                raise
            try: return json.loads(marker.read_text()) == closed
            except json.JSONDecodeError: return False
        return True

    def wait(self, ident, *, seconds=150):
        deadline = time.monotonic()+seconds
        while time.monotonic() < deadline:
            value = self.result(ident)
            if value is not None: return value
            time.sleep(.25)
        return None

    def file(self, relative):
        if not isinstance(relative,str) or len(relative)>240: raise NativePhotoError('Neplatný soubor.')
        parts=Path(relative).parts
        if len(parts)!=2 or Path(relative).is_absolute() or any(x in {'.','..'} for x in parts):
            raise NativePhotoError('Neplatný soubor.')
        request_id(parts[0])
        return self.safe(self.root/'exports'/relative)

    def cached_bytes(self):
        count = total = 0
        for name in ('exports','inspection'):
            folder=self.safe(self.root/name)
            if folder.exists():
                for p in folder.glob('*/*'):
                    self.safe(p)
                    if p.is_file():
                        count += 1; total += p.stat().st_size
                        if count>20000: raise NativePhotoError('Úložiště vyžaduje úklid potvrzený uživatelem.')
        return total

    def catalog(self, response):
        path=self.file(response['catalog'])
        if path.name!='catalog.json' or path.stat().st_size>256*1024*1024 or sha(path)!=response['sha256']:
            raise NativePhotoError('Seznam fotografií neprošel ověřením.')
        rows=json.loads(path.read_text())
        if not isinstance(rows,list) or len(rows)!=response['total'] or len({r['asset_id'] for r in rows})!=len(rows):
            raise NativePhotoError('Seznam fotografií je neúplný.')
        return rows

    def inspection_file(self, relative):
        if not isinstance(relative,str): raise NativePhotoError('Neplatný náhled.')
        parts=Path(relative).parts
        if len(parts)!=2 or parts[1] not in {f'slot{i}.jpg' for i in range(8)}: raise NativePhotoError('Neplatný náhled.')
        request_id(parts[0])
        path=self.safe(self.root/'inspection'/relative)
        if path.stat().st_size>600*1024: raise NativePhotoError('Náhled je příliš velký.')
        return path
