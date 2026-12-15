"""Loopback-only counts. Compare the raw local timeline with the real search predicates."""
from datetime import datetime
import math

from app.personal_connector import ConnectorError
from app.personal_connector_archive import summary
from app.personal_connector_groups import scope_error
from app.personal_connector_media import _rows, _timestamp
from app.personal_connector_media_files import local_stamp, media_folders
from app.personal_connector_search import (
    APPLE_EPOCH, PRAGUE, _history, _permissions, _query, _text_rows, _verified_chats,
)

END = 253402300799 - APPLE_EPOCH - 86400
KINDS = ('photo', 'video', 'audio', 'document', 'sticker', 'other')


def _bucket():
    return dict(records=0, first=None, last=None, in_period=0)


def _add(bucket, stamp, period):
    bucket['records'] += 1
    if not isinstance(stamp, (float, int)) or not math.isfinite(stamp) or not 0 <= stamp < END:
        bucket['undated'] = bucket.get('undated', 0) + 1
        return
    if bucket['first'] is None or stamp < bucket['first']:
        bucket['first'] = stamp
    if bucket['last'] is None or stamp > bucket['last']:
        bucket['last'] = stamp
    bucket['in_period'] += int(period[0] <= stamp < period[1])


def _finish(bucket):
    for key in ('first','last'):
        if bucket[key] is not None:
            bucket[key] = _timestamp(bucket[key])


def _chat(db, chat, alias, group, period, include_media):
    result = dict(alias=alias, chat_type='group' if group else 'direct',
                  rows=_bucket(), raw_text=_bucket(), text=_bucket(), media=None)
    extra = '' if not include_media else ''',
        m.Z_PK, i.ZMESSAGE, i.ZMEDIALOCALPATH, i.ZFILESIZE, i.ZVCARDSTRING'''
    join = '' if not include_media else 'LEFT JOIN ZWAMEDIAITEM i ON i.Z_PK=m.ZMEDIAITEM'
    allowed = '' if include_media else 'AND m.ZMESSAGETYPE=0'
    if include_media:
        result['media'] = {kind:dict(**_bucket(), searchable=0, searchable_in_period=0,
            local=0, local_in_period=0, no_path=0, unverified=0, bad_link=0) for kind in KINDS}
        visible = {item.message:kind for item,kind in
                   _rows(db, chat, group, 0, END, metadata_only=True)}
    files = []
    for (stamp, typ, *meta) in db.execute(f"""
        SELECT m.ZMESSAGEDATE, m.ZMESSAGETYPE {extra}
        FROM ZWAMESSAGE m {join} WHERE m.ZCHATSESSION=? {allowed}""", (chat,)):
        _add(result['rows'], stamp, period)
        if typ == 0:
            _add(result['raw_text'], stamp, period)
        if not include_media:
            continue
        msg, back, path, size, mime = meta
        if typ not in (1,2,3,8,11,15) and not path and not (isinstance(size,int) and size > 0):
            continue
        # A media row can also carry link decorations on an ordinary text.
        # Do not count such rows simply because the foreign key exists.
        kind = visible.get(msg, {1:'photo',2:'video',3:'audio',8:'document',11:'video'}.get(typ,'other'))
        if typ == 15:
            kind = 'sticker' if isinstance(mime,str) and mime.casefold().startswith('image/') else 'other'
        bucket = result['media'][kind]
        _add(bucket, stamp, period)
        within = isinstance(stamp,(int,float)) and period[0] <= stamp < period[1]
        if msg in visible:
            bucket['searchable'] += 1
            bucket['searchable_in_period'] += int(within)
        if back != msg or back is None:
            bucket['bad_link'] += 1
        elif not path:
            bucket['no_path'] += 1
        else:
            files.append((kind,path,size,within))
    for (stamp,) in _text_rows(db,chat,group,0,END,metadata_only=True):
        _add(result['text'], stamp, period)
    for bucket in [result['rows'],result['raw_text'],result['text'],*(result['media'] or {}).values()]:
        _finish(bucket)
    return result, files


def diagnose(connector, payload):
    if (not isinstance(payload,dict) or payload.get('action') != 'history_diagnostics'
            or set(payload) - {'action','from_date','to_date'} or None in payload.values()):
        raise ConnectorError('INVALID_ARGUMENTS','Vyber období pro kontrolu historie.')
    start,end,_ = _query([],payload.get('from_date'),payload.get('to_date'),1,allow_empty=True)
    permitted,aliases = _permissions(connector,None)
    pending = []
    with _history() as (db, identity):
        chats = _verified_chats(db,identity,permitted)
        for key,(alias,group) in chats.items():
            _,phone,grant = permitted[alias.casefold()]
            result,files = _chat(db,key,alias,group,(start,end),bool(grant.get('media_nonce')))
            pending.append((result,files,phone,grant))
    # Do not pin the WhatsApp WAL during filesystem work. No file contents or downloads.
    for result,files,phone,grant in pending:
        first = result['rows']['first']
        baseline = datetime.fromisoformat(first).timestamp()-APPLE_EPOCH if first else None
        result['imports'] = summary(connector,grant,(start,end),baseline)
        if files:
            folders = media_folders(phone,grant)
            for kind,path,size,within in files:
                bucket = result['media'][kind]
                if type(size) is int and local_stamp(path,size,folders):
                    bucket['local'] += 1
                    bucket['local_in_period'] += int(within)
                else:
                    bucket['unverified'] += 1
    if _permissions(connector,None) != (permitted,aliases):
        scope_error()
    with _history() as (db, current):
        if current != identity or _verified_chats(db,current,permitted) != chats:
            scope_error()
    return dict(source='whatsapp_mac', checked_at=datetime.now(PRAGUE).isoformat(timespec='seconds'),
                from_date=payload.get('from_date'), to_date=payload.get('to_date'),
                chats=[entry[0] for entry in pending], iphone_compared=False, complete_history=False)
