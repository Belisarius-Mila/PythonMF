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


def comparison_keys(card):
    # At most two changed hash bits leave one of these three disjoint bands intact.
    bits = card['feature']['bits']
    return [(0, bits & 0x3fffff), (1, (bits >> 22) & 0x1fffff), (2, bits >> 43)]


def public_card(card):
    return {k:v for k,v in card.items() if k not in ('feature','signature')}


def group_cards(cards, comparisons=()):
    clusters = []
    for card in sorted(cards, key=lambda x: (x['created'], x['id'])):
        for cluster in clusters:
            if len(cluster) < 20 and all(match(card, other) for other in cluster):
                cluster.append(card)
                break
        else:
            clusters.append([card])
    # Only add older/other batches to a group anchored by a photo in this batch.
    candidates = defaultdict(list)
    for i, members in enumerate(clusters):
        first = members[0]
        for key in comparison_keys(first):
            candidates[key].append(i)
        slot = int(first['created']//30)
        for neighbor in (slot-1,slot,slot+1):
            candidates[(3,neighbor)].append(i)
    for card in comparisons:
        keys = comparison_keys(card) + [(3,int(card['created']//30))]
        possible = {i for key in keys for i in candidates.get(key, ())}
        for i in sorted(possible):
            members = clusters[i]
            if len(members) < 20 and all(match(card, other) for other in members):
                members.append(card)
                break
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
        group['cards'] = [public_card(c) for c in group['cards']]
    return groups


class PhotoReview:
    def __init__(self, library):
        self.lib = library
        with library.connect() as db:
            db.execute("CREATE TABLE IF NOT EXISTS review_signatures(photo_id TEXT PRIMARY KEY, version TEXT, digest TEXT)")
            db.execute("""CREATE TABLE IF NOT EXISTS review_items (
                position INTEGER PRIMARY KEY, snapshot TEXT NOT NULL, state TEXT NOT NULL DEFAULT 'pending',
                photo_id TEXT UNIQUE, feature TEXT, preview BLOB, decision TEXT NOT NULL DEFAULT 'undecided')""")

    def start(self, ident, after=None):
        from app.photo_library_native import request_id
        request_id(ident)
        if after is not None:
            request_id(after)
        request = {'after':after} if after is not None else {}
        with self.lib.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            existing = db.execute("SELECT * FROM jobs WHERE id=?", (ident,)).fetchone()
            if existing:
                if existing['kind'] != 'review' or json.loads(existing['payload']).get('_request', {}) != request:
                    raise PhotoError('Tento požadavek patří jinému výběru.')
                return self.lib.public_job(existing)
            prior = db.execute("SELECT * FROM jobs WHERE kind='review' ORDER BY rowid DESC LIMIT 1").fetchone()
            if db.execute("SELECT 1 FROM jobs WHERE kind='review_retry' AND status IN ('queued','running')").fetchone():
                raise PhotoError('Nejdřív nech doběhnout opakované načítání náhledů.')
            previous = json.loads(prior['payload']) if prior else {}
            number = previous.get('batch', 1)
            phase = 'review_catalog'
            catalog = None
            if after is not None:
                if prior and previous.get('_request', {}).get('after') == after:
                    return self.lib.public_job(prior)
                if not prior or prior['id'] != after or prior['status'] != 'done':
                    raise PhotoError('Sada se změnila nebo ještě není dokončená. Obnov přehled.')
                if json.loads(prior['result']).get('left') == 0:
                    raise PhotoError('V tomto výběru už nejsou další fotografie.')
                number += 1
                catalog = self.lib.setting(db, 'review_catalog_id') or prior['id']
            elif prior:
                if prior['status'] != 'failed':
                    return self.lib.public_job(prior)
                if prior['phase'] == 'review_preview':
                    phase = 'review_preview'
            result = self.lib._insert_job(db, ident, 'review', request)
            payload = {'_request': request, 'batch':number, 'catalog_id':catalog,
                       'scan_id':previous.get('scan_id') or (prior['id'] if prior else ident)}
            progress = prior['result'] if phase == 'review_preview' else '{}'
            db.execute("UPDATE jobs SET phase=?,payload=?,result=? WHERE id=?",
                       (phase, encode(payload), progress, ident))
        self.lib.kick()
        return result

    def retry(self, ident, batch):
        from app.photo_library_native import request_id
        request_id(ident)
        if type(batch) is not int or not 1 <= batch < 100_000_000:
            raise PhotoError('Vyber platnou sadu fotografií.')
        request = {'batch':batch}
        first = (batch-1)*LIMIT
        with self.lib.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            existing = db.execute('SELECT * FROM jobs WHERE id=?', (ident,)).fetchone()
            if existing:
                return self.lib._insert_job(db, ident, 'review_retry', request)
            prior = db.execute("SELECT payload,status FROM jobs WHERE kind='review' ORDER BY rowid DESC LIMIT 1").fetchone()
            if not prior or batch > json.loads(prior['payload']).get('batch', 1):
                raise PhotoError('Tato sada fotografií neexistuje.')
            if prior['status'] != 'done' or db.execute(
                    "SELECT 1 FROM jobs WHERE kind='review_retry' AND status IN ('queued','running')").fetchone():
                raise PhotoError('Nejdřív nech doběhnout načítání náhledů.')
            total = db.execute("""SELECT count(*) FROM review_items
                                  WHERE position BETWEEN ? AND ? AND state='unavailable'""",
                               (first,first+LIMIT-1)).fetchone()[0]
            if total == 0:
                raise PhotoError('V této sadě už nejsou nedostupné náhledy.')
            db.execute("""UPDATE jobs SET status='failed',message='Původní pokus byl nahrazen novým načítáním.'
                          WHERE kind='review_retry' AND status='uncertain' AND json_extract(payload,'$.batch')=?""", (batch,))
            self.lib._insert_job(db, ident, 'review_retry', request)
            progress = {'total':total,'processed':0,'remaining':total,'unavailable':0}
            db.execute("UPDATE jobs SET phase='review_catalog', result=? WHERE id=?", (encode(progress),ident))
            result = self.lib.public_job(db.execute('SELECT * FROM jobs WHERE id=?', (ident,)).fetchone())
        self.lib.kick()
        return result

    def advance(self, row):
        lib = self.lib
        ident = row['id']
        phase = row['phase']
        payload = json.loads(row['payload'])
        first = (payload.get('batch', 1)-1)*LIMIT
        bounds = (first,first+LIMIT-1)
        retry = row['kind'] == 'review_retry'
        state = 'unavailable' if retry else 'pending'
        cursor = payload.get('cursor', first-1)
        with lib.connect() as db:
            batch = db.execute("""SELECT position,snapshot FROM review_items
                                 WHERE position BETWEEN ? AND ? AND state=? AND position>? ORDER BY position LIMIT ?""",
                               (*bounds,state,cursor,BATCH)).fetchall()
        catalog_id = row['native_id']
        cached = None
        if phase == 'review_catalog':
            op = phase
            params = {'start':'0001-01-01T00:00:00Z', 'end':'9999-12-31T23:59:59Z'}
            if not retry and payload.get('catalog_id') and not row['launched']:
                receipt = lib.bridge.result(payload['catalog_id'])
                if receipt and receipt.get('status') == 'catalog_ready':
                    cached = receipt
                    catalog_id = payload['catalog_id']
        else:
            if not batch:
                lib.update_job(ident, status='done')
                return True
            op = 'preview'
            params = {'scan_id':payload.get('scan_id', ident), 'items':[
                {k:json.loads(r['snapshot'])[k] for k in ('asset_id','fingerprint','cloud_id')} for r in batch]}
        if cached is not None:
            result = cached
        elif row['launched']:
            result = lib.bridge.result(row['native_id'])
        else:
            if op == 'preview':
                budget = QUOTA-lib.bridge.cached_bytes()
                if budget < 2*1024**2 or lib.disk(lib.root).free < 3*1024**3:
                    raise PhotoError('Pro náhledy není dost místa.')
                params['byte_budget'] = budget
            lib.update_job(ident, status='running', launched=1, payload=encode({**payload,'launched_at':lib.clock()}))
            result = lib.bridge.submit(op, row['native_id'], params)
        if result is None:
            if row['launched'] and lib.clock()-payload.get('launched_at',row['created']) > 360:
                lib.update_job(ident, status='uncertain', message='Čeká se na výsledek původního čtení z Fotek.')
                return True
            return False
        if result.get('status') != ('catalog_ready' if op == 'review_catalog' else 'preview_ready'):
            raise PhotoError('Fotky nepřipravily náhledy. Ověř přístup na Macu.')
        progress = json.loads(row['result'])
        with lib.connect() as db:
            if retry:
                db.execute('BEGIN IMMEDIATE')
                current = db.execute('SELECT status,native_id FROM jobs WHERE id=?', (ident,)).fetchone()
                if current['native_id'] != row['native_id'] or current['status'] not in {'queued','running','uncertain'}:
                    return True
            if op == 'review_catalog':
                catalog = lib.bridge.catalog(result)
                if retry:
                    fresh = {snap['asset_id']:snap for snap in catalog}
                    missing = db.execute("""SELECT position,snapshot FROM review_items
                                            WHERE position BETWEEN ? AND ? AND state='unavailable'""", bounds)
                    for record in missing.fetchall():
                        old = json.loads(record['snapshot'])
                        current = fresh.get(old['asset_id'])
                        if current and current['fingerprint'] != old['fingerprint']:
                            db.execute('UPDATE review_items SET snapshot=? WHERE position=?',
                                       (encode(current),record['position']))
                else:
                    seen = {r[0] for r in db.execute("SELECT json_extract(snapshot,'$.asset_id') FROM review_items")}
                    unseen = [snap for snap in catalog if snap['asset_id'] not in seen]
                    picked = sample_days(unseen, ident)
                    db.executemany("INSERT INTO review_items(position,snapshot) VALUES(?,?)",
                                   [(first+i, encode(s)) for i, s in enumerate(picked)])
                    lib.set_setting(db, 'review_catalog_id', catalog_id)
                    progress['left'] = len(unseen)-len(picked)
            else:
                items = result['items']
                if len(items) != len(batch):
                    raise PhotoError('Dávka náhledů není úplná.')
                for record, item in zip(batch, items):
                    self.save_item(db, record, item)
                if retry:
                    payload['cursor'] = batch[-1]['position']
                    progress['processed'] += len(batch)
                    progress['remaining'] -= len(batch)
                    progress['unavailable'] += sum(bool(item.get('unavailable')) for item in items)
            if retry:
                native_id = str(uuid5(UUID(ident), 'preview-' + str(payload.get('cursor', first-1))))
                db.execute("UPDATE jobs SET phase='review_preview',status=?,message='',launched=0,native_id=?,result=?,payload=? WHERE id=?",
                           ('queued' if progress['remaining'] else 'done',native_id,encode(progress),encode(payload),ident))
                return True
            stats = db.execute("""SELECT count(*), count(*) FILTER(WHERE state='pending'),
                              count(*) FILTER(WHERE state='unavailable'), min(position) FILTER(WHERE state='pending')
                              FROM review_items WHERE position BETWEEN ? AND ?""", bounds).fetchone()
            total, pending, unavailable, next_position = stats
            progress.update(total=total, processed=total-pending, remaining=pending, unavailable=unavailable)
            native_id = str(uuid5(UUID(ident), 'preview-' + str(next_position)))
            db.execute("UPDATE jobs SET phase='review_preview',status=?,message='',launched=0,native_id=?,result=? WHERE id=?",
                       ('queued' if pending else 'done', native_id, encode(progress), ident))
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
        for job in db.execute("SELECT id,status,payload FROM jobs WHERE kind='delete' AND status IN ('queued','running','uncertain') ORDER BY rowid"):
            for ident in json.loads(job['payload'])['ids']:
                pending[ident] = (job['status'],job['id'])
        return pending

    def view(self, batch=None):
        with self.lib.connect() as db:
            db.execute('BEGIN')
            job = db.execute("SELECT * FROM jobs WHERE kind='review' ORDER BY rowid DESC LIMIT 1").fetchone()
            if not job:
                return {'job':None,'groups':[]}
            latest = json.loads(job['payload']).get('batch', 1)
            selected = latest if batch is None else batch
            if type(selected) is not int or not 1 <= selected <= latest:
                raise PhotoError('Tato sada fotografií neexistuje.')
            pending = self.pending_deletions(db)
            returned = {tuple(row) for row in db.execute("""SELECT DISTINCT
                        json_extract(item.value,'$.id'),json_extract(item.value,'$._review_version')
                        FROM jobs j,json_each(j.payload,'$.rows') AS item
                        WHERE j.kind='delete' AND j.status='not_started'""")}
            marked = []
            bounds = ((selected-1)*LIMIT, selected*LIMIT-1)
            total, pending_count, unavailable = db.execute("""SELECT count(*), count(*) FILTER(WHERE state='pending'),
                count(*) FILTER(WHERE state='unavailable') FROM review_items WHERE position BETWEEN ? AND ?""", bounds).fetchone()
            retry = db.execute("""SELECT * FROM jobs WHERE kind='review_retry' AND json_extract(payload,'$.batch')=?
                                  ORDER BY rowid DESC LIMIT 1""", (selected,)).fetchone()
            retry_active = bool(db.execute("""SELECT 1 FROM jobs WHERE kind='review_retry'
                                              AND status IN ('queued','running')""").fetchone())

            def read_cards(outside):
                condition = 'NOT BETWEEN' if outside else 'BETWEEN'
                rows = db.execute(f"""SELECT r.position,r.photo_id,r.snapshot,r.feature,r.decision,p.source_deleted,
                                   p.snapshot AS current, sig.version AS verified_version,sig.digest
                                   FROM review_items r JOIN photos p ON p.id=r.photo_id
                                   LEFT JOIN review_signatures sig ON sig.photo_id=p.id
                                   WHERE r.state='ready' AND r.position {condition} ? AND ? ORDER BY r.position""", bounds)
                for r in rows:
                    snap = json.loads(r['snapshot'])
                    if r['source_deleted'] or json.loads(r['current'])['fingerprint'] != snap['fingerprint']:
                        continue
                    delete_status, source = pending.get(r['photo_id'], (None,None))
                    card = dict(id=r['photo_id'], version=snap['fingerprint'], created=snap['created'],
                                batch=r['position']//LIMIT+1, favorite=bool(snap.get('favorite')),
                                edited=bool(snap.get('edited')), live=bool(snap.get('live')),
                                screenshot=bool(snap.get('screenshot')), can_delete=bool(snap.get('can_delete') and snap.get('cloud_id')),
                                signature=r['digest'] if r['verified_version']==snap['fingerprint'] else None,
                                feature=json.loads(r['feature']), decision=r['decision'], delete_status=delete_status)
                    if card['decision']=='remove':
                        card['returned'] = (card['id'],card['version']) in returned
                        if delete_status == 'uncertain':
                            card['verify_source'] = source
                        marked.append(public_card(card))
                    yield card

            groups = group_cards(read_cards(False), read_cards(True))
            return {'job':self.lib.public_job(job), 'groups':groups, 'marked':marked, 'batch':selected,
                    'batch_progress':{'total':total,'processed':total-pending_count,'unavailable':unavailable},
                    'retry_job':self.lib.public_job(retry) if retry else None, 'retry_active':retry_active,
                    'latest_batch':latest, 'left':json.loads(job['result']).get('left')}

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
