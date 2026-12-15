"""Common filters and provenance for live and imported rows."""
from collections import defaultdict
from datetime import datetime
import hashlib
import heapq
import re
import unicodedata

from app.personal_connector import ConnectorError
from app.personal_connector_export import BIDI
from app.personal_connector_groups import _label
from app.personal_connector_search import APPLE_EPOCH, PRAGUE

LIMITATION='Jen dostupná historie Macu a potvrzené importy. Nula shod nevylučuje starší obsah na telefonu.'


def filters(operator,from_time,to_time):
    def minute(value,otherwise):
        if value is None:
            return otherwise
        if not isinstance(value,str) or not re.fullmatch(r'(?:[01][0-9]|2[0-3]):[0-5][0-9]',value):
            raise ConnectorError('INVALID_ARGUMENTS','Zadej čas v rozsahu 00:00 až 23:59.')
        return int(value[:2])*60+int(value[3:])
    lo,hi=minute(from_time,0),minute(to_time,1439)
    if lo>hi or operator not in ('AND','OR'):
        raise ConnectorError('INVALID_ARGUMENTS','Zkontroluj pořadí časů a operátor AND nebo OR.')
    return (lo,hi) if from_time is not None or to_time is not None else None


def in_time(stamp,window):
    if not window:
        return True
    if stamp is None:
        return False
    dt=datetime.fromtimestamp(stamp+APPLE_EPOCH,PRAGUE)
    return window[0]<=dt.hour*60+dt.minute<=window[1]


def sender_for(row,alias,group):
    if row['mine']:
        return 'Já'
    if not row['sender']:
        return None
    return _label(row['sender']) if group or row['mine'] is None else alias


_SKEW=3


def overlap_pairs(events):
    """Pair exact seconds first. Allow clock skew only for mutual, unique matches."""
    groups=defaultdict(dict)
    for index,second,key,native in events:
        if key is not None:
            groups[key].setdefault(second,([],[]))[0 if native else 1].append(index)
    for seconds in groups.values():
        for live,imported in seconds.values():
            while live and imported:
                yield live.pop(),imported.pop()

        def unique_neighbour(second,side):
            choices=[(t,i) for t in range(second-_SKEW,second+_SKEW+1)
                     if t in seconds for i in seconds[t][side]]
            return choices[0] if len(choices)==1 else None

        for second,(live,_) in seconds.items():
            if len(live)!=1:
                continue
            candidate=unique_neighbour(second,1)
            if candidate and unique_neighbour(candidate[0],0)==(second,live[0]):
                yield live[0],candidate[1]


def _identity(sender,mine,text):
    if not sender:
        return None
    normalized=unicodedata.normalize('NFC',text.translate(BIDI).replace('\r\n','\n').strip())
    return bool(mine),unicodedata.normalize('NFC',sender).casefold(),hashlib.sha256(normalized.encode()).digest()


def _distinct(batch):
    if len(batch)<2:
        yield from batch
        return
    events=((i,int(stamp),_identity(sender,mine,text),source=='whatsapp_mac')
            for i,(stamp,mine,text,sender,source) in enumerate(batch))
    duplicate={i for _,i in overlap_pairs(events)}
    for i,item in enumerate(batch):
        if i not in duplicate:
            yield item


def text_stream(live,archive,alias,members):
    """Compare only adjacent time windows from the same authorized chat."""
    group=members is not None
    def native():
        for stamp,mine,body,member in live:
            if not isinstance(body,str) or not isinstance(stamp,(float,int)):
                raise ConnectorError('SEARCH_SCOPE_UNVERIFIED','Neověřitelný řádek WhatsAppu.')
            sender='Já' if mine else (members.get(member) if group else alias)
            yield stamp,mine,body,sender,'whatsapp_mac'
    def imported():
        for row in archive:
            yield row['stamp'],row['mine'],row['body'],sender_for(row,alias,group),row['source']
    if not archive:
        yield from native()
        return
    batch=[]
    for item in heapq.merge(native(),imported(),key=lambda x:x[0],reverse=True):
        if batch and int(batch[-1][0])-int(item[0])>_SKEW:
            yield from _distinct(batch)
            batch=[]
        batch.append(item)
    yield from _distinct(batch)
