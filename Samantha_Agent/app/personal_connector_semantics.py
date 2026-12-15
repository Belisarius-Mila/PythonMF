"""One-shot read-only E5 inference. No photo index, model setup or remote fallback."""
import base64
import json
import math
from pathlib import Path
import struct
import subprocess
import sys

if __name__!="__main__":
    from app.personal_connector import ConnectorError


def vector(text,kind):
    from app.photo_library_caption_index import ROOT
    exe=ROOT/'runtime/bin/python'
    if not exe.is_file() or not (ROOT/'probe.json').is_file():
        return None
    try:
        job=subprocess.run([str(exe),'-I','-B',str(Path(__file__).resolve())],
            input=json.dumps([kind,text[:1000]],ensure_ascii=False).encode(),capture_output=True,timeout=15,check=True,
            env={'HOME':str(Path.home()),'PATH':'/usr/bin:/bin','HF_HUB_OFFLINE':'1',
                 'OPENBLAS_NUM_THREADS':'1','TOKENIZERS_PARALLELISM':'false'})
        if len(job.stdout)==384*4:
            return base64.b64encode(job.stdout).decode('ascii')
    except (OSError,subprocess.SubprocessError):
        pass
    return None


def similarity(left,right):
    a,b=(struct.unpack('<384f',base64.b64decode(v,validate=True)) for v in (left,right))
    return round(sum(x*y for x,y in zip(a,b)),5)


def query_vector(query):
    if not isinstance(query,str) or not 2<=len(query.strip())<=len(query)<=300 or any(ord(ch)<32 for ch in query):
        raise ConnectorError('INVALID_ARGUMENTS','Zadej krátký slovní popis toho, co hledáš.')
    result=vector(query,'query')
    if not result:
        raise ConnectorError('SEARCH_INDEX_UNAVAILABLE','Místní model pro významové hledání není dostupný.')
    return result


if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    from app.photo_library_caption_index import E5Encoder
    kind,text=json.loads(sys.stdin.buffer.read(8192))
    parts=E5Encoder().encode([text],kind)['vectors']
    v=sum(parts)/len(parts)
    norm=math.sqrt(float(v@v))
    if norm>0 and math.isfinite(norm):
        sys.stdout.buffer.write((v/norm).astype('<f4').tobytes())
