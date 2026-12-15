"""Common filters and provenance for live and imported rows."""
from collections import Counter
from datetime import datetime
import hashlib
import heapq
import re
import unicodedata

from app.personal_connector import ConnectorError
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


def _identity(stamp,sender,text):
    if not sender:
        return None
    normalized=unicodedata.normalize('NFC',text.replace('\r\n','\n').strip())
    return int(stamp),sender.casefold(),hashlib.sha256(normalized.encode()).digest()


def text_stream(live,archive,alias,members):
    """Deduplicate one-to-one only when sender, second and whole text agree."""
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
    native_counts=Counter()
    for item in heapq.merge(native(),imported(),key=lambda x:x[0],reverse=True):
        if archive:
            key=_identity(item[0],item[3],item[2])
            if item[4]=='whatsapp_mac':
                native_counts[key]+=1
            elif key and native_counts[key]:
                native_counts[key]-=1
                continue
        yield item
