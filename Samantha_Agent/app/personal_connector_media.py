"""Scoped WhatsApp attachment metadata and explicit, short-lived previews."""
from bisect import bisect_left, bisect_right
from collections import namedtuple
from contextlib import contextmanager
from datetime import datetime
import hashlib
import hmac
from itertools import chain
import json
import re

from app.personal_connector import ConnectorError
from app.personal_connector_archive import fetch
from app.personal_connector_archive_files import available, original
from app.personal_connector_unified import LIMITATION, filters, in_time, overlap_pairs, sender_for
from app.personal_connector_groups import UNKNOWN, group_members, member_labels, scope_error
from app.personal_connector_media_files import checked_file, local_stamp, make_preview, media_folders
from app.personal_connector_search import (
    APPLE_EPOCH, PRAGUE, _alias, _fold, _history, _permissions, _query, _verified_chats,
)

KINDS = ('all', 'video', 'photo', 'audio', 'document')
REFERENCE = re.compile(r'wm1_([0-9]{10})_([0-9a-f]{32})_([0-9a-f]{32})')
REFERENCE_SECONDS = 600
FIELDS = {'contact_alias','all_allowed','keywords','media_type','author','from_date','to_date',
          'min_seconds','max_seconds','local_only','context_minutes','limit','offset',
          'min_bytes','max_bytes','from_time','to_time','operator','semantic_query'}
Attachment = namedtuple('Attachment', 'message media stamp mine member message_type text title mime '
                                      'relative size duration')


def _invalid():
    raise ConnectorError('INVALID_ARGUMENTS', 'Zkontroluj rozsah chatů, typ přílohy a filtry hledání.')


def _expired():
    raise ConnectorError('MEDIA_CHANGED', 'Odkaz už neplatí nebo se příloha změnila. Vyhledej ji znovu.')


@contextmanager
def _scope(connector, key):
    original, aliases = _permissions(connector, key)
    allowed = {k:v for k,v in original.items() if v[2].get('media_nonce')}
    if not allowed:
        raise ConnectorError('MEDIA_DISABLED', 'Na Macu povol přílohy a náhledy pro vybraný chat.')
    with _history() as (db, identity):
        chats = _verified_chats(db, identity, allowed)
        yield db, chats, allowed, aliases, len(original) - len(allowed)
    if _permissions(connector, key) != (original, aliases):
        scope_error()


def _rows(db, chat, group, start, end, *, metadata_only=False):
    fields = 'NULL,NULL' if metadata_only else 'm.ZTEXT,i.ZTITLE'
    rows = db.execute(f"""
        SELECT m.Z_PK,i.Z_PK,m.ZMESSAGEDATE,m.ZISFROMME,m.ZGROUPMEMBER,m.ZMESSAGETYPE,
               {fields},i.ZVCARDSTRING,i.ZMEDIALOCALPATH,i.ZFILESIZE,i.ZMOVIEDURATION
        FROM ZWAMESSAGE m JOIN ZWAMEDIAITEM i ON i.Z_PK=m.ZMEDIAITEM AND i.ZMESSAGE=m.Z_PK
        WHERE m.ZCHATSESSION=? AND (?=1 OR m.ZGROUPMEMBER IS NULL)
          AND m.ZMESSAGETYPE IN (1,2,3,8,11,15) AND m.ZMESSAGEDATE>=? AND m.ZMESSAGEDATE<?
          AND m.ZISFROMME IN (0,1) AND m.ZMESSAGEERRORSTATUS=0 AND m.ZMESSAGESTATUS>0
        ORDER BY m.ZMESSAGEDATE DESC,m.Z_PK DESC
    """, (chat, int(group), start, end))
    for row in rows:
        item = Attachment(*row)
        # Voice notes may include a codec parameter, e.g. audio/ogg; codecs=opus.
        mime = item.mime.partition(';')[0].strip().casefold() if isinstance(item.mime, str) else ''
        if not re.fullmatch(r'[a-z0-9.+-]{1,20}/[a-z0-9.+-]{1,80}', mime):
            mime = 'application/octet-stream'
        kind = {'image':'photo', 'video':'video', 'audio':'audio'}.get(mime.split('/')[0])
        if not kind and item.message_type != 8:
            continue
        duration = item.duration if kind in ('video','audio') and isinstance(item.duration, (int,float)) and 0 < item.duration < 86400 else None
        size = item.size if type(item.size) is int and item.size > 0 else None
        yield item._replace(mime=mime, duration=duration, size=size), kind or 'document'


def _metadata(item):
    # Local paths are internal identifiers, not original file names. Do not expose them.
    title = item.title if isinstance(item.title, str) else ''
    if title == item.relative or title.lstrip().startswith(('Media/', '/Users/', 'file://')):
        title = ''
    filename = None
    if item.message_type == 8:
        for value in (item.text, title):
            if isinstance(value, str) and re.fullmatch(r'[^/\\:\x00-\x1f]{1,160}\.[A-Za-z0-9]{1,10}', value):
                filename = value
                if filename == title:
                    title = ''
                break
    return filename, title


def _terms(text, patterns):
    folded = _fold(text or '')
    return [term for term, rx in patterns if rx.search(folded)]


def _nearby(db, chat, group, start, end, patterns, extra=(), captions=()):
    # One ordered pass per chat. No N+1 scans, no adjacent message bodies in results.
    times, hits = [], []
    for stamp, text in db.execute("""
        SELECT ZMESSAGEDATE,ZTEXT FROM ZWAMESSAGE
        WHERE ZCHATSESSION=? AND (?=1 OR ZGROUPMEMBER IS NULL) AND ZMESSAGETYPE=0
          AND ZMESSAGEDATE>=? AND ZMESSAGEDATE<? AND ZISFROMME IN (0,1)
          AND ZMESSAGEERRORSTATUS=0 AND ZMESSAGESTATUS>0 AND ZTEXT IS NOT NULL
        ORDER BY ZMESSAGEDATE,Z_PK""", (chat, int(group), start, end)):
        terms = _terms(text, patterns)
        if terms:
            times.append(stamp)
            hits.append(terms)
    if extra or captions:
        combined=list(zip(times,hits))
        for row in chain(extra,captions):
            if row['stamp'] is None or not row['body']:
                continue
            terms=_terms(row['body'],patterns)
            if terms:
                combined.append((row['stamp'],terms))
        combined.sort(key=lambda hit:hit[0])
        return [v[0] for v in combined],[v[1] for v in combined]
    return times, hits


def _nearest(stamp, times, hits, window, required=None):
    if stamp is None:
        return None
    if required:
        # All missing terms must occur in the same nearby message.
        lo,hi=bisect_left(times,stamp-window),bisect_right(times,stamp+window)
        picked=min((i for i in range(lo,hi) if required.issubset(hits[i])),
                   key=lambda i:abs(times[i]-stamp),default=None)
        return None if picked is None else {'relative_seconds':round(times[picked]-stamp),'matched_terms':hits[picked]}
    index = bisect_left(times, stamp)
    valid = [i for i in (index-1, index) if 0 <= i < len(times) and abs(times[i]-stamp) <= window]
    if not valid:
        return None
    picked = min(valid, key=lambda i: abs(times[i]-stamp))
    return {'relative_seconds':round(times[picked]-stamp), 'matched_terms':hits[picked]}


def _tag(grant, *values):
    raw = json.dumps(values, separators=(',',':'), ensure_ascii=False).encode()
    return hmac.new(grant['media_nonce'].encode(), raw, hashlib.sha256).hexdigest()[:32]


def _locator(grant, item, expires, archived=None):
    if archived is not None:
        return _tag(grant,'archive',expires,grant['store'],grant['chat'],grant['nonce'],archived)
    return _tag(grant, 'row', expires, grant['store'], grant['chat'], grant['nonce'],
                item.message, item.media, item.stamp, item.mine, item.member, item.message_type,
                item.relative, item.mime, item.size, item.duration)


def _previewable(item, kind, stamp):
    if not stamp or not item.size:
        return False
    if kind == 'video':
        return item.mime in ('video/mp4','video/quicktime') and item.size <= 512 * 1024**2
    return kind == 'photo' and item.mime in ('image/jpeg','image/webp','image/png','image/heic','image/heif') and item.size <= 32 * 1024**2


def _timestamp(stamp):
    return datetime.fromtimestamp(stamp + APPLE_EPOCH, PRAGUE).isoformat(timespec='seconds')


def _items(db,chat,group,start,end,archive):
    for item,kind in _rows(db,chat,group,start,end):
        yield item,kind,None
    yield from _archived_items(archive)


def _archived_items(archive):
    for row in archive:
        yield Attachment(-int(row['id'][:15],16),None,row['stamp'],row['mine'],None,None,None,
                         row['body'],row['mime'],None,row.get('size'),row.get('duration')),row['kind'],row


@contextmanager
def _search_snapshot(connector,key,pinned,start,end,undated,context_patterns):
    """Finish timed WhatsApp SQL before checking potentially large files on disk."""
    sources = {}
    with _scope(connector,key) as (db,chats,allowed,aliases,skipped):
        if pinned is not None and pinned != allowed:
            scope_error()
        for chat,(alias,group) in chats.items():
            grant = allowed[alias.casefold()][2]
            members = member_labels(group_members(db,chat),aliases) if group else {}
            live = list(_items(db,chat,group,start,end,()))
            archive = fetch(connector,grant,True,start,end,include_undated=undated)
            nearby = _nearby(db,chat,group,start,end,context_patterns,
                             fetch(connector,grant,False,start,end),archive) if context_patterns else ([],[])
            sources[chat] = members,live,archive,nearby
    yield chats,allowed,skipped,sources
    # Include revoke/regrant, changed members and contact labels during hashing.
    with _scope(connector,key) as (_,current,grants,labels,omitted):
        if (current,grants,labels,omitted)!=(chats,allowed,aliases,skipped):
            scope_error()


def _origin(archived):
    return {'source':archived['source'] if archived else 'whatsapp_mac','coverage_limit':LIMITATION}


def _merge_overlaps(hits):
    """Clock skew is admissible for identical hashes, never for metadata alone."""
    events=[]
    for i,(_,info,sha) in enumerate(hits):
        sender=info['sender']
        if not info['sent_at'] or not sender or sender in (UNKNOWN,'Neznámý autor') or not info['size_bytes']:
            continue
        event=info['chat_alias'],sender.casefold(),bool(info.get('from_me')),info['media_type'],info['size_bytes']
        if sha:
            key=(*event,'sha',sha)
        elif info['file_name'] and info['caption']:
            key=(*event,'metadata',info['sent_at'],info['file_name'],info['caption'])
        else:
            continue
        second=int(datetime.fromisoformat(info['sent_at']).timestamp())
        events.append((i,second,key,info['source']=='whatsapp_mac'))
    merged=[(rank,info) for rank,info,_ in hits]
    for native,imported in overlap_pairs(events):
        rank,info=merged[imported]
        old_rank,old=merged[native]
        if (bool(info.get('media_id')),info['available_locally'])<(
                bool(old.get('media_id')),old['available_locally']):
            rank,info=old_rank,old
        merged[native]=(rank,dict(info,sources=[old['source'],hits[imported][1]['source']]))
        merged[imported]=None
    return [hit for hit in merged if hit is not None]


def search_media(connector, args):
    if (not isinstance(args, dict) or set(args) - FIELDS or any(v is None for v in args.values())
            or ('contact_alias' in args) == ('all_allowed' in args)
            or ('all_allowed' in args and args['all_allowed'] is not True)):
        _invalid()
    key = _alias(args['contact_alias']).casefold() if 'contact_alias' in args else None
    author = _alias(args['author']).casefold() if 'author' in args else None
    operator=args.get('operator','OR')
    window=filters(operator,args.get('from_time'),args.get('to_time'))
    sizes='min_bytes' in args or 'max_bytes' in args
    min_size,max_size=args.get('min_bytes',0),args.get('max_bytes',2**53-1)
    if type(min_size) is not int or type(max_size) is not int or not 0<=min_size<=max_size<2**53:
        _invalid()
    kind_filter = args.get('media_type', 'video')
    limit, offset = args.get('limit', 10), args.get('offset', 0)
    minutes, local = args.get('context_minutes', 15), args.get('local_only', False)
    low, high = args.get('min_seconds', 0), args.get('max_seconds', 86400)
    duration_filter = 'min_seconds' in args or 'max_seconds' in args
    if (kind_filter not in KINDS or type(local) is not bool
            or any(type(n) is not int for n in (minutes,low,high,offset))
            or not 0 <= minutes <= 30 or not 0 <= low <= high <= 86400 or not 0 <= offset <= 100000
            or (duration_filter and kind_filter in ('photo','document'))):
        _invalid()
    start, end, patterns = _query(args.get('keywords', []), args.get('from_date'), args.get('to_date'),
                                  limit, allow_empty='keywords' not in args)
    # Czech inflections of a common family search, without matching e.g. "přede".
    patterns = [(term, re.compile(r'(?<!\w)ded(?:a|y|ovi|u|ou|o|ove|ecek|eck\w*|ous\w*)(?!\w)')
                 if _fold(term) in ('deda','dedecek') else rx) for term, rx in patterns]
    from app.personal_connector_analysis import indexed
    from app.personal_connector_semantics import similarity, query_vector
    from app.personal_connector_visual import indexed as visual_index, query_models
    from app.personal_connector_visual_model import score as visual_score
    query = image_query = pinned = None
    limitation = ''
    semantic = 'semantic_query' in args
    if semantic:
        if kind_filter=='document':
            _invalid()
        allowed,_=_permissions(connector,key)
        if not any(record[2].get('media_nonce') for record in allowed.values()):
            raise ConnectorError('MEDIA_DISABLED','Přílohy nejsou povolené.')
        pinned = {k:v for k,v in allowed.items() if v[2].get('media_nonce')}
        if kind_filter in ('photo','all'):
            query,image_query,limitation=query_models(connector,pinned,args['semantic_query'])
        else:
            query=query_vector(args['semantic_query'])
    analysed=embedded=0
    found = []
    checked = missing = unknown = imported = 0
    expires = int(connector.clock()) + REFERENCE_SECONDS
    undated = not ('from_date' in args or 'to_date' in args or window)
    with _search_snapshot(connector,key,pinned,start,end,undated,patterns if minutes else ()) as snapshot:
        chats,allowed,skipped,sources = snapshot
        for chat, (alias, group) in chats.items():
            _, phone, grant = allowed[alias.casefold()]
            folders = media_folders(phone, grant)
            members,live,archive,(times,hits) = sources.pop(chat)
            imported+=len(archive)
            features=indexed(connector,grant)
            visual=(visual_index(connector,grant,vectors=image_query is not None)
                    if kind_filter in ('photo','all') else {})
            for item, kind, archived in chain(live,_archived_items(archive)):
                if kind_filter not in ('all',kind) or not in_time(item.stamp,window):
                    continue
                checked += 1
                if sizes and (item.size is None or not min_size<=item.size<=max_size):
                    continue
                sender = (sender_for(archived,alias,group) if archived else
                          ('Já' if item.mine else (members.get(item.member) if group else alias)))
                if not sender:
                    unknown += 1
                if author is not None and (not sender or _fold(sender) != _fold(author) or (_fold(author)=='ja' and not item.mine)):
                    continue
                if duration_filter and (item.duration is None or not low <= item.duration <= high):
                    continue
                filename,title=(archived['filename'],item.title) if archived else _metadata(item)
                direct = {'caption':_terms(title, patterns), 'filename':_terms(filename, patterns)}
                locator=_locator(grant,item,0,archived) if features or visual else None
                feature=features.get(locator)
                picture=visual.get(locator) if kind=='photo' else None
                stamp=None
                score=None
                from_pixels=False
                if feature or picture:
                    stamp=available(archived) if archived else local_stamp(item.relative,item.size,folders)
                    if feature and (not stamp or list(stamp)!=feature['stamp']):
                        feature=None
                    if picture and (not stamp or stamp!=picture.stamp):
                        picture=None
                if feature or picture:
                    analysed+=1
                if feature:
                    scenes=feature['scenes']
                    direct['description']=_terms(' '.join(s['description'] for s in scenes),patterns)
                    direct['ocr']=_terms(' '.join(s['ocr'] for s in scenes),patterns)
                    direct['transcript']=_terms(feature['transcript'],patterns)
                if picture and image_query is not None:
                    score=visual_score(image_query,picture.vector)
                    from_pixels=score is not None
                if score is None and feature and feature['vector'] and query:
                    score=similarity(query,feature['vector'])
                if score is not None or (not semantic and (picture or (feature and feature['vector']))):
                    embedded+=1
                if semantic and score is None:
                    continue
                direct = {field:terms for field,terms in direct.items() if terms}
                remaining={term for term,_ in patterns}-{term for terms in direct.values() for term in terms}
                incomplete=not direct or operator=='AND' and remaining
                near = _nearest(item.stamp,times,hits,minutes*60,remaining if operator=='AND' else None) if incomplete else None
                if patterns and incomplete and near is None:
                    continue
                if not stamp and item.size:
                    stamp=available(archived) if archived else local_stamp(item.relative,item.size,folders)
                if not stamp:
                    missing += 1
                    if local:
                        continue
                info = {'chat_alias':alias,'chat_type':'group' if group else 'direct',
                        'sent_at':_timestamp(item.stamp) if item.stamp is not None else None,
                        'sender':sender or ('Neznámý autor' if archived else UNKNOWN),
                        'from_me':bool(item.mine) if item.mine is not None else None,
                        **_origin(archived),
                        'media_type':kind,'mime_type':item.mime,'size_bytes':item.size,
                        'duration_seconds':item.duration,'file_name':filename,'caption':title[:300] or None,
                        'available_locally':bool(stamp),'direct_matches':direct,'nearby_match':near}
                if feature:
                    # OCR and transcript text stay local. Return bounded labels and time offsets.
                    info['scene_hints']=[dict(seconds=s['seconds'],description=s['description'][:140])
                                         for s in feature['scenes']]
                if score is not None:
                    info['semantic_score']=score
                    info['coverage_limit']+=(' Podobnost podle obrazu.' if from_pixels else ' Podobnost podle popisu a textu.')
                    info['coverage_limit']+=' Neověřuje osobu ani rok.'
                if archived:
                    info['captured_at']=archived.get('captured_at')
                    info['file_created_at']=datetime.fromtimestamp(archived['file_created'],PRAGUE).isoformat() if archived.get('file_created') else None
                    info['container_created_at']=archived.get('container_created')
                if _previewable(item, kind, stamp):
                    token = _locator(grant, item, expires,archived)
                    info['media_id'] = f'wm1_{expires}_{token}_' + _tag(grant, 'file', token, stamp)
                # The closest contextual match ranks after all direct matches.
                rank = (bool(near), abs(near['relative_seconds']) if near else 0, -(item.stamp if item.stamp is not None else -1), -item.message)
                sha=archived.get('sha') if archived else picture.sha if picture else feature.get('sha') if feature else None
                found.append(((int(not from_pixels),-score if score is not None else 0,*rank),info,sha))
    found=_merge_overlaps(found)
    found.sort(key=lambda hit: hit[0])
    if image_query is not None and query is not None:
        # SigLIP and E5 cosine scores have different distributions. Interleave
        # within-model ranks, rather than letting one score range dominate.
        from itertools import zip_longest
        by_model = [[hit for hit in found if hit[0][0]==model] for model in (0,1)]
        found = [hit for pair in zip_longest(*by_model) for hit in pair if hit is not None]
    return {'state':'done','mode':'live','coverage':'local_media_and_archive' if imported else 'local_media_metadata',
            'coverage_limit':LIMITATION+(' Významově lze řadit jen již analyzované přílohy.' if semantic else '')+limitation,
            'analysis_coverage':{'analyzed':analysed,'with_vector':embedded,'semantic_ranking':semantic},
            'complete_history':False,'chats_checked':len(chats),
            'chats_without_media_permission':skipped,'checked':checked,'unknown_senders':unknown,
            'unavailable_matches':missing, 'total_matches':len(found), 'offset':offset,
            'has_more':offset+limit<len(found), 'matches':[row for _,row in found[offset:offset+limit]]}


def _resolve(connector, key, reference):
    expires = int(reference[1])
    now = connector.clock()
    if not now < expires <= now + REFERENCE_SECONDS:
        _expired()
    with _scope(connector, key) as (db, chats, allowed, _, _):
        alias, phone, grant = allowed[key]
        chat = grant['chat']
        if len(chats) != 1 or chat not in chats:
            scope_error()
        folders = media_folders(phone, grant)
        archive=fetch(connector,grant,True,include_undated=True)
        for item, kind, archived in _items(db,chat,phone is None,0,253402300799-APPLE_EPOCH,archive):
            token = _locator(grant, item, expires,archived)
            if not hmac.compare_digest(token, reference[2]):
                continue
            stamp = available(archived) if archived else local_stamp(item.relative,item.size,folders)
            if not _previewable(item, kind, stamp) or not hmac.compare_digest(
                    _tag(grant, 'file', token, stamp), reference[3]):
                _expired()
            return item, kind, stamp, folders, alias, archived
    _expired()


def preview_media(connector, args):
    if (not isinstance(args, dict) or set(args) != {'media_id','contact_alias'}
            or not isinstance(args['media_id'], str)):
        _invalid()
    reference = REFERENCE.fullmatch(args['media_id'])
    if not reference:
        _invalid()
    key = _alias(args['contact_alias']).casefold()
    resolved = _resolve(connector, key, reference)
    item, kind, stamp, folders, alias, archived = resolved
    context = original(archived) if archived else checked_file(item.relative,item.size,folders,stamp)
    with context as source:
        result = make_preview(source, kind, item.duration)
    # Re-open both databases after decoding. Discard a changed message, file or permission.
    if _resolve(connector, key, reference) != resolved:
        _expired()
    return {'state':'done','mode':'live','media_type':kind,'chat_alias':alias,
            'sent_at':_timestamp(item.stamp) if item.stamp is not None else None,
            'coverage':'preview_only','available_locally':True,**_origin(archived),**result}
