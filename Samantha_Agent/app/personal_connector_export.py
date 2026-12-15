"""Read one explicitly selected WhatsApp iOS export. No extraction to user paths."""
from collections import Counter
from contextlib import contextmanager, ExitStack
from datetime import datetime
import hashlib
import io
import mimetypes
import os
from pathlib import Path
import re
import stat
import unicodedata
import zipfile

from app.personal_connector import ConnectorError, _dataless
from app.personal_connector_search import PRAGUE, APPLE_EPOCH, _fold

MIB = 1024**2
MAX_INPUT = 8 * 1024 * MIB
MAX_MEMBER = 1024 * MIB
MAX_TEXT = 24 * MIB
MAX_ROWS = 150000
MAX_FILES = 12000
HEADER = re.compile(
    r'^\[?(\d{1,4})\s*([./-])\s*(\d{1,2})\s*\2\s*(\d{1,4})\.?,?\s+'
    r'(\d{1,2}):(\d\d)(?::(\d\d))?(?:\s*([AP]M))?'
    r'(?:\]\s*|\s+[-–]\s+)(.*)$', re.I)
ATTACH = re.compile(r'<(?:attached|příloha|přiloženo|attachment|angehängt|allegato|fichier joint)\s*:\s*([^<>\n]+)>'
                    r'|^([^\n<>]+?)\s+\((?:file attached|soubor přiložen|přiložený soubor)\)',re.I)
OMITTED = {'image omitted':'photo','photo omitted':'photo','video omitted':'video',
           'audio omitted':'audio','voice message omitted':'audio','document omitted':'document',
           'media omitted':'document','obrazek vynechan':'photo','video vynechano':'video',
           'zvuk vynechan':'audio','dokument vynechan':'document','media vynechana':'document'}
MIME = {'.opus':'audio/ogg','.m4a':'audio/mp4','.ogg':'audio/ogg','.mov':'video/quicktime',
        '.heic':'image/heic','.webp':'image/webp','.mp4':'video/mp4'}
BIDI = str.maketrans('', '', '\u200e\u200f\u202a\u202b\u202c\u2066\u2067\u2068\u2069\ufeff')


def reject(message='Nepodporovaný nebo neúplný export. Vyber ZIP nebo text přímo z WhatsAppu.'):
    raise ConnectorError('INVALID_EXPORT', message)


def safe_name(name):
    name = unicodedata.normalize('NFC',name.strip())
    if (not name or name in ('.','..') or len(name)>255 or re.search(r'[/\\:\x00-\x1f]',name)
            or name.translate(BIDI)!=name):
        reject()
    return name


def classify(name):
    ext=Path(name).suffix.casefold()
    mime=MIME.get(ext) or mimetypes.guess_type(name)[0] or 'application/octet-stream'
    return {'audio':'audio','video':'video','image':'photo'}.get(mime.split('/')[0],'document'),mime


def _header(line, order):
    match=HEADER.match(line)
    if not match:
        return None
    a,_,b,c,h,m,s,ampm,body=match.groups()
    if len(a)==4:
        year,month,day=int(a),int(b),int(c)
    else:
        year,month,day=int(c),int(b),int(a)
        if order=='mdy':
            month,day=day,month
        if len(c)==2:
            year+=2000
    hour=int(h)
    if ampm:
        if not 1<=hour<=12:
            reject()
        hour=hour%12+12*(ampm.upper()=='PM')
    try:
        local=datetime(year,month,day,hour,int(m),int(s or 0),tzinfo=PRAGUE)
    except ValueError:
        reject('Zkontroluj pořadí dne a měsíce v exportu.')
    if year<2001 or year>2100 or datetime.fromtimestamp(local.timestamp(),PRAGUE)!=local:
        reject('Datum v exportu nelze převést do pražského času.')
    return int(local.timestamp()-APPLE_EPOCH),body,local.utcoffset()!=local.replace(fold=1).utcoffset()


def _omission(text,raw_last):
    """Keep the caption. iOS prefixes an inline omission with a direction mark."""
    whole=OMITTED.get(_fold(text.strip('<> ')))
    if whole:
        return whole,''
    # Do not reinterpret a sentence ending in the same words as an attachment.
    _,mark,tail=raw_last.rstrip().replace('\u200f','\u200e').rpartition('\u200e')
    tail=tail.strip()
    if mark and tail and text.endswith(tail):
        kind=OMITTED.get(_fold(tail.strip('<> ')))
        if kind:
            return kind,text[:-len(tail)].rstrip()
    return 'text',text


def parse_text(data,order='dmy'):
    if order not in ('dmy','mdy') or len(data)>MAX_TEXT:
        reject()
    try:
        decoded=data.decode('utf-8-sig')
    except UnicodeDecodeError:
        reject('Text exportu musí být v UTF-8.')
    if '\x00' in decoded:
        reject()
    rows=[]
    ignored=ambiguous=0
    lines=None
    for raw in decoded.splitlines():
        line=raw.translate(BIDI)
        header=_header(line,order)
        if header is None:
            if lines is not None:
                lines.append(line)
                if line.strip():
                    rows[-1]=(stamp,sender.strip(),lines,raw)
            elif line.strip():
                ignored+=1
            continue
        stamp,content,fold=header
        sender,sep,text=content.partition(': ')
        if not sep or not sender.strip() or len(sender)>100:
            ignored+=1
            lines=None
            continue
        ambiguous+=int(fold)
        lines=[text]
        rows.append((stamp,sender.strip(),lines,raw))
        if len(rows)>MAX_ROWS:
            reject('Příliš mnoho řádků v jednom exportu.')
    messages=[]
    occurrences=Counter()
    for stamp,sender,parts,raw_last in rows:
        text='\n'.join(parts).strip()
        if not text:
            ignored+=1
            continue
        if len(text)>65536:
            reject('Příliš dlouhá zpráva v exportu.')
        attachment=ATTACH.search(text)
        filename=None
        kind,mime='text',None
        if attachment:
            filename=safe_name(attachment.group(1) or attachment.group(2))
            text=(text[:attachment.start()]+text[attachment.end():]).strip()
            kind,mime=classify(filename)
        else:
            kind,text=_omission(text,raw_last)
        key=(stamp,sender,text,filename,kind)
        occurrences[key]+=1
        messages.append(dict(stamp=stamp,sender=sender,body=text,filename=filename,kind=kind,
                             mime=mime,ordinal=occurrences[key]))
    if not messages:
        reject()
    return messages,ignored,ambiguous


def stamp(info):
    return info.st_dev,info.st_ino,info.st_size,info.st_mtime_ns,info.st_ctime_ns


@contextmanager
def input_file(path):
    if path.resolve()!=path:
        reject()
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    with os.fdopen(fd,'rb') as raw:
        info=os.fstat(fd)
        if (not stat.S_ISREG(info.st_mode) or info.st_nlink!=1 or _dataless(info)
                or not 0<info.st_size<=MAX_INPUT):
            reject('Vyber běžný místně dostupný soubor do 8 GiB.')
        yield raw,info
        if stamp(os.fstat(fd))!=stamp(info) or stamp(path.lstat())!=stamp(info):
            reject('Soubor se změnil. Zvol jej znovu.')


def _members(archive):
    entries={}
    total=0
    if len(archive.infolist())>MAX_FILES:
        reject()
    for item in archive.infolist():
        parts=item.filename.rstrip('/').split('/')
        if (any(p in ('','.','..') for p in parts) or '\\' in item.filename or ':' in item.filename
                or len(parts)>3 or item.flag_bits&1 or item.orig_filename!=item.filename
                or stat.S_IFMT(item.external_attr>>16) not in (0,stat.S_IFREG,stat.S_IFDIR)):
            reject('ZIP obsahuje nebezpečnou cestu, odkaz nebo šifrovanou položku.')
        if item.is_dir() or parts[0]=='__MACOSX' or parts[-1].startswith('.'):
            continue
        name=safe_name(parts[-1])
        total+=item.file_size
        if (name.casefold() in entries or total>MAX_INPUT or item.file_size>MAX_MEMBER
                or item.file_size>max(4*MIB,200*item.compress_size)
                or item.compress_type not in (zipfile.ZIP_DEFLATED,zipfile.ZIP_STORED)):
            reject('ZIP má nejednoznačné názvy, nepodporovanou kompresi nebo překračuje limit.')
        entries[name.casefold()]=item
    return entries


def _match_names(entries,rows):
    """Some iOS ZIPs store UTF-8 bytes without setting the UTF-8 flag."""
    wanted={r['filename'].casefold() for r in rows if r['filename']}
    matched={}
    for key,item in entries.items():
        if not item.flag_bits & 0x800 and not item.filename.isascii():
            try:
                # Reverse zipfile's CP437 decoding before normalization or case folding.
                decoded=item.filename.rsplit('/',1)[-1].encode('cp437').decode('utf-8')
            except UnicodeError:
                pass
            else:
                alternate=unicodedata.normalize('NFC',decoded.strip()).casefold()
                if alternate!=key and alternate in wanted:
                    if key in wanted or alternate in entries or alternate in matched:
                        reject('ZIP obsahuje nejednoznačné názvy příloh.')
                    key=safe_name(decoded).casefold()
        matched[key]=item  # Always open the original, validated ZipInfo.
    return matched


def digest(stream,expected):
    h=hashlib.sha256()
    total=0
    while chunk:=stream.read(MIB):
        total+=len(chunk)
        if total>expected:
            reject()
        h.update(chunk)
    if total!=expected or not total:
        reject()
    return h.hexdigest()


@contextmanager
def read_export(path,order):
    """Expose only referenced files. A standalone file never invents a sender or send time."""
    with ExitStack() as stack:
        raw,info=stack.enter_context(input_file(path))
        entries={}
        source='iphone_txt'
        if path.suffix.casefold()=='.zip':
            source='iphone_zip'
            z=stack.enter_context(zipfile.ZipFile(raw))
            entries=_members(z)
            names=[n for n in entries if n.endswith('.txt')]
            name='_chat.txt' if '_chat.txt' in names else (names[0] if len(names)==1 else None)
            if name is None or entries[name].file_size>MAX_TEXT:
                reject('ZIP musí obsahovat jeden rozpoznatelný text chatu.')
            text=z.read(entries.pop(name))
            def open_entry(key):
                return z.open(entries[key])
        elif path.suffix.casefold()=='.txt':
            text=raw.read(MAX_TEXT+1)
        else:
            if info.st_size>MAX_MEMBER:
                reject('Samostatná příloha překročila 1 GiB.')
            name=safe_name(path.name)
            kind,mime=classify(name)
            row=dict(stamp=None,sender='',body='',filename=name,kind=kind,mime=mime,ordinal=1)
            @contextmanager
            def standalone(_):
                raw.seek(0)
                yield raw
            yield 'standalone',[row],{name.casefold():info.st_size},standalone,0,0,info
            return
        rows,ignored,ambiguous=parse_text(text,order)
        entries=_match_names(entries,rows)
        sizes={k:v.file_size for k,v in entries.items() if v.file_size}
        yield source,rows,sizes,open_entry if entries else None,ignored,ambiguous,info
