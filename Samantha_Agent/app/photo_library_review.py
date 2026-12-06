"""Private, resumable review of a bounded sample of visible still photographs."""
from collections import defaultdict
from datetime import datetime
import hashlib
import io
import json
import random
from uuid import UUID, uuid4, uuid5
from zoneinfo import ZoneInfo

from PIL import Image, ImageFilter, ImageStat

from app.photo_library import PhotoError, QUOTA, encode

BATCH = 8
LIMIT = 400
ZONE = ZoneInfo('Europe/Prague')


def sample_days(rows, seed):
    days = defaultdict(list)
    for row in rows:
        day = datetime.fromtimestamp(row['created'], ZONE).date()
        days[day].append(row)
    rng = random.Random(seed)
    ordered = sorted(days)
    buckets = [ordered[i*len(ordered)//4:(i+1)*len(ordered)//4] for i in range(4)]
    for bucket in buckets:
        rng.shuffle(bucket)
    # Start with a short series so the first comparison can be shown quickly.
    selected = []
    first = next((day for bucket in buckets for day in bucket if 10 <= len(days[day]) <= 15), None)
    if first:
        selected.extend(days.pop(first))
    for _ in range(max(map(len, buckets), default=0)):
        for bucket in buckets:
            if bucket:
                day = bucket.pop()
                if day in days and len(days[day]) <= LIMIT - len(selected):
                    selected.extend(days.pop(day))
    # A library consisting of a few very large days still gives a useful sample.
    for day in sorted(days):
        if len(selected) == LIMIT:
            break
        count = min(LIMIT-len(selected), len(days[day]))
        start = rng.randrange(len(days[day])-count+1)
        selected.extend(days[day][start:start+count])
    return selected


def inspect_image(path, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise PhotoError('Náhled se změnil během přípravy.')
    with Image.open(io.BytesIO(raw)) as im:
        im = im.convert('RGB')
        im.thumbnail((768, 768))
        view = io.BytesIO()
        im.save(view, 'JPEG', quality=78)
        colors = list(im.resize((4, 4), Image.Resampling.BOX).tobytes())
        gray = im.convert('L')
        grid = gray.resize((9, 8), Image.Resampling.LANCZOS).tobytes()
        bits = sum((grid[y*9+x] > grid[y*9+x+1]) << (8*y+x) for y in range(8) for x in range(8))
        gray.thumbnail((192, 192))
        edges = gray.filter(ImageFilter.FIND_EDGES)
        if min(edges.size) > 2:
            edges = edges.crop((1, 1, edges.width-1, edges.height-1))
        return view.getvalue(), dict(bits=bits, colors=colors, sharp=round(ImageStat.Stat(edges).mean[0], 1),
                                     light=round(ImageStat.Stat(gray).mean[0]), ratio=round(im.width/im.height, 3))


def match(a, b):
    x, y = a['feature'], b['feature']
    if a['screenshot'] != b['screenshot'] or abs(x['ratio']/y['ratio']-1) > .07:
        return None
    bits = (x['bits'] ^ y['bits']).bit_count()
    if bits > 10:
        return None
    color = sum(abs(i-j) for i, j in zip(x['colors'], y['colors'])) / len(x['colors'])
    if bits <= 2 and color <= 3:
        return 'copies'
    if abs(a['created']-b['created']) <= 30 and color <= 17:
        return 'series'
    return None


def group_cards(cards):
    clusters = []
    for card in sorted(cards, key=lambda x: (x['created'], x['id'])):
        for cluster in clusters:
            if len(cluster) < 20 and all(match(card, other) for other in cluster):
                cluster.append(card)
                break
        else:
            clusters.append([card])
    groups = []
    singles = defaultdict(list)
    for members in clusters:
        if len(members) == 1:
            card = members[0]
            key = 'screens' if card['screenshot'] else 'other'
            if key == 'other' and (card['feature']['light'] < 20 or card['feature']['light'] > 240 or card['feature']['sharp'] < 2):
                key = 'quality'
            singles[key].append(card)
            continue
        kind = 'copies' if all(match(c, d) == 'copies' for i, c in enumerate(members) for d in members[:i]) else 'series'
        best = max(members, key=lambda c: (c['favorite'] or c['edited'], c['feature']['sharp']))
        groups.append({'kind':kind, 'cards':members, 'suggested':best['id']})
    for key in ('screens','quality','other'):
        for i in range(0, len(singles[key]), 12):
            groups.append({'kind':key, 'cards':singles[key][i:i+12]})
    for group in groups:
        if group['kind'] == 'copies':
            signatures = [c.get('signature') for c in group['cards']]
            if all(isinstance(s, str) for s in signatures):
                group['verification'] = ('unavailable' if not all(signatures) else
                                         'same' if len(set(signatures)) == 1 else 'different')
        group['cards'] = [{k:v for k,v in c.items() if k not in ('feature','signature')} for c in group['cards']]
    return groups


class PhotoReview:
    def __init__(self, library):
        self.lib = library
        with library.connect() as db:
            db.execute("CREATE TABLE IF NOT EXISTS review_signatures(photo_id TEXT PRIMARY KEY, version TEXT, digest TEXT)")
            db.execute("""CREATE TABLE IF NOT EXISTS review_items (
                position INTEGER PRIMARY KEY, snapshot TEXT NOT NULL, state TEXT NOT NULL DEFAULT 'pending',
                photo_id TEXT UNIQUE, feature TEXT, preview BLOB, decision TEXT NOT NULL DEFAULT 'undecided')""")

    def start(self, ident):
        from app.photo_library_native import request_id
        request_id(ident)
        with self.lib.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            prior = db.execute("SELECT * FROM jobs WHERE kind='review' ORDER BY rowid DESC LIMIT 1").fetchone()
            if prior and (prior['id'] == ident or prior['status'] != 'failed'):
                return self.lib.public_job(prior)
            result = self.lib._insert_job(db, ident, 'review', {})
            phase = 'review_preview' if db.execute('SELECT 1 FROM review_items LIMIT 1').fetchone() else 'review_catalog'
            db.execute("UPDATE jobs SET phase=? WHERE id=?", (phase, ident))
        self.lib.kick()
        return result

    def advance(self, row):
        lib = self.lib
        ident = row['id']
        phase = row['phase']
        with lib.connect() as db:
            batch = db.execute("SELECT * FROM review_items WHERE state='pending' ORDER BY position LIMIT ?", (BATCH,)).fetchall()
        if phase == 'review_catalog':
            op = phase
            params = {'start':'0001-01-01T00:00:00Z', 'end':'9999-12-31T23:59:59Z'}
        else:
            if not batch:
                lib.update_job(ident, status='done')
                return True
            op = 'preview'
            params = {'scan_id':ident, 'items':[
                {k:json.loads(r['snapshot'])[k] for k in ('asset_id','fingerprint','cloud_id')} for r in batch]}
        if row['launched']:
            result = lib.bridge.result(row['native_id'])
        else:
            if op == 'preview':
                budget = QUOTA-lib.bridge.cached_bytes()
                if budget < 2*1024**2 or lib.disk(lib.root).free < 3*1024**3:
                    raise PhotoError('Pro náhledy není dost místa.')
                params['byte_budget'] = budget
            lib.update_job(ident, status='running', launched=1, payload=encode({'_request':{}, 'launched_at':lib.clock()}))
            result = lib.bridge.submit(op, row['native_id'], params)
        if result is None:
            if row['launched'] and lib.clock()-json.loads(row['payload']).get('launched_at',row['created']) > 360:
                lib.update_job(ident, status='uncertain', message='Čeká se na výsledek původního čtení z Fotek.')
                return True
            return False
        if result.get('status') != ('catalog_ready' if op == 'review_catalog' else 'preview_ready'):
            raise PhotoError('Fotky nepřipravily náhledy. Ověř přístup na Macu.')
        with lib.connect() as db:
            if op == 'review_catalog':
                picked = sample_days(lib.bridge.catalog(result), ident)
                db.executemany("INSERT INTO review_items(position,snapshot) VALUES(?,?) ON CONFLICT(position) DO NOTHING",
                               [(i, encode(s)) for i, s in enumerate(picked)])
            else:
                items = result['items']
                if len(items) != len(batch):
                    raise PhotoError('Dávka náhledů není úplná.')
                for record, item in zip(batch, items):
                    self.save_item(db, record, item)
            pending = db.execute("SELECT min(position),count(*) FROM review_items WHERE state='pending'").fetchone()
            total = db.execute("SELECT count(*) FROM review_items").fetchone()[0]
            progress = {'total':total,'processed':total-pending[1], 'remaining':pending[1],
                        'unavailable':db.execute("SELECT count(*) FROM review_items WHERE state='unavailable'").fetchone()[0]}
            native_id = str(uuid5(UUID(ident), 'preview-' + str(pending[0])))
            db.execute("UPDATE jobs SET phase='review_preview',status=?,message='',launched=0,native_id=?,result=? WHERE id=?",
                       ('queued' if pending[1] else 'done', native_id, encode(progress), ident))
        return True

    def verify_originals(self, ident, ids, versions):
        with self.lib.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            rows = self.check(db, ids, versions)
            if len(rows) < 2:
                raise PhotoError('Pro porovnání vyber alespoň dvě fotografie.')
            data = {'items':self.lib.snapshots(rows),'ids':ids}
            pending = db.execute("SELECT * FROM jobs WHERE kind='review_verify' AND status IN ('queued','running','uncertain') AND json_extract(payload,'$.ids')=json(?)", (encode(ids),)).fetchone()
            if pending:
                return self.lib.public_job(pending)
            result = self.lib._insert_job(db,ident,'review_verify',data)
        self.lib.kick()
        return result

    def check_resources(self, row):
        lib = self.lib
        data = json.loads(row['payload'])
        if row['launched']:
            result = lib.bridge.result(row['native_id'])
        else:
            lib.update_job(row['id'],status='running',launched=1)
            result = lib.bridge.submit('review_verify',row['native_id'],{'items':data['items']})
        if result is None:
            if lib.clock()-row['created'] > 360:
                lib.update_job(row['id'],status='uncertain',message='Ověření souborů dosud nemá výsledek.')
                return True
            return False
        if result.get('status') != 'resources_checked' or [r['asset_id'] for r in result['items']] != [r['asset_id'] for r in data['items']]:
            raise PhotoError('Originály se nepodařilo bezpečně porovnat.')
        with lib.connect() as db:
            for pid, item, answer in zip(data['ids'], data['items'], result['items']):
                db.execute('INSERT OR REPLACE INTO review_signatures VALUES(?,?,?)',(pid,item['fingerprint'],answer['signature']))
            db.execute("UPDATE jobs SET status='done',message='' WHERE id=?",(row['id'],))
        return True

    def save_item(self, db, record, item):
        snap = json.loads(record['snapshot'])
        if item['asset_id'] != snap['asset_id']:
            raise PhotoError('Náhled neodpovídá vybrané fotografii.')
        if item.get('unavailable'):
            db.execute("UPDATE review_items SET state='unavailable' WHERE position=?", (record['position'],))
            return
        if item['fingerprint'] != snap['fingerprint']:
            raise PhotoError('Verze náhledu se změnila.')
        preview, feature = inspect_image(self.lib.bridge.inspection_file(item['file']), item['sha256'])
        snap.update({k:v for k,v in item.items() if k not in ('file','sha256')})
        old = db.execute('SELECT * FROM photos WHERE asset_id=?',(snap['asset_id'],)).fetchone()
        pid = old['id'] if old else str(uuid4())
        if not old:
            db.execute('INSERT INTO photos(id,asset_id,snapshot) VALUES(?,?,?)',(pid,snap['asset_id'],encode(snap)))
        elif json.loads(old['snapshot'])['fingerprint'] != snap['fingerprint']:
            db.execute('UPDATE photos SET snapshot=?,working=NULL,thumb=NULL,original=NULL WHERE id=?',(encode(snap),pid))
        else:
            db.execute('UPDATE photos SET snapshot=? WHERE id=?',(encode(snap),pid))
        db.execute("UPDATE review_items SET state='ready',snapshot=?,photo_id=?,feature=?,preview=? WHERE position=?",
                   (encode(snap),pid,encode(feature),preview,record['position']))

    def pending_deletions(self, db):
        pending = {}
        for job in db.execute("SELECT status,payload FROM jobs WHERE kind='delete' AND status IN ('queued','running','uncertain')"):
            for ident in json.loads(job['payload'])['ids']:
                pending[ident] = job['status']
        return pending

    def view(self):
        with self.lib.connect() as db:
            db.execute('BEGIN')
            pending = self.pending_deletions(db)
            job = db.execute("SELECT * FROM jobs WHERE kind='review' ORDER BY rowid DESC LIMIT 1").fetchone()
            cards = []
            for r in db.execute("""SELECT r.photo_id,r.snapshot,r.feature,r.decision,p.source_deleted,p.snapshot AS current, sig.version AS verified_version,sig.digest
                                  FROM review_items r JOIN photos p ON p.id=r.photo_id LEFT JOIN review_signatures sig ON sig.photo_id=p.id WHERE r.state='ready' ORDER BY r.position"""):
                snap = json.loads(r['snapshot'])
                if r['source_deleted'] or json.loads(r['current'])['fingerprint'] != snap['fingerprint']:
                    continue
                cards.append(dict(id=r['photo_id'], version=snap['fingerprint'], created=snap['created'],
                                  favorite=bool(snap.get('favorite')), edited=bool(snap.get('edited')), live=bool(snap.get('live')),
                                  screenshot=bool(snap.get('screenshot')), can_delete=bool(snap.get('can_delete') and snap.get('cloud_id')),
                                  signature=r['digest'] if r['verified_version']==snap['fingerprint'] else None,
                                  feature=json.loads(r['feature']), decision=r['decision'], delete_status=pending.get(r['photo_id'])))
        return {'job':self.lib.public_job(job) if job else None, 'groups':group_cards(cards)}

    def picture(self, ident, version):
        with self.lib.connect() as db:
            row = db.execute("SELECT preview,snapshot FROM review_items WHERE photo_id=?",(ident,)).fetchone()
            if not row or json.loads(row['snapshot'])['fingerprint'] != version:
                raise PhotoError('Náhled této verze není dostupný.')
            return row['preview']

    def check(self, db, ids, versions, *, marked=False):
        rows = self.lib.selection(db, ids)
        if marked and set(ids).intersection(self.pending_deletions(db)):
            raise PhotoError('Výběr už má neuzavřené mazání. Ověř původní operaci.')
        if not isinstance(versions, list) or len(versions) != len(rows):
            raise PhotoError('Neplatný výběr náhledů.')
        for row, version in zip(rows, versions):
            entry = db.execute('SELECT snapshot,decision FROM review_items WHERE photo_id=?',(row['id'],)).fetchone()
            if (not entry or row['source_deleted'] or json.loads(entry['snapshot'])['fingerprint'] != version
                    or json.loads(row['snapshot'])['fingerprint'] != version or (marked and entry['decision'] != 'remove')):
                raise PhotoError('Výběr se změnil. Obnov náhledy.')
        return rows

    def decide(self, ids, versions, decision):
        if decision not in ('keep','remove','undecided'):
            raise PhotoError('Neplatná volba.')
        with self.lib.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            rows = self.check(db, ids, versions)
            if set(ids).intersection(self.pending_deletions(db)):
                raise PhotoError('U snímku probíhá mazání nebo ověření výsledku.')
            if decision == 'remove' and any(not self.lib.card(row)['can_delete'] for row in rows):
                raise PhotoError('Některý originál nelze smazat.')
            db.executemany('UPDATE review_items SET decision=? WHERE photo_id=?',[(decision, i) for i in ids])
        return {'ok':True}
