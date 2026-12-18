"""Offline SigLIP 2 encoder. Only fixed-size RGB pixels or a short query cross stdin."""
import hashlib
import math
import os
from pathlib import Path
import re
import stat
import struct
import subprocess
import sys

MODEL = 'siglip2-base-patch16-224-u8-i8-v1'
SIDE = 224
DIM = 768
BATCH = 20
PIXELS = SIDE * SIDE * 3
SIZE = DIM * 2
_FILES = {
    'vision_model_uint8.onnx': '5f2b401c1a4fc095702a5d45348e17ad46c4f87064085365b43c6e8eaa5c0070',
    'text_model_int8.onnx': '3a0603d3a00c05a80a6ded4743c16aaac7b1e62cdcc7e362e7ce418659b96400',
    'tokenizer.json': 'cb9140fae3ac5122c972d37adf83e1248471a38147ad76f8215c8872c6fd8322',
}

# Add cues to the original query only. No machine translation service, aliases
# or generated claims about the photograph. Match whole words, not substrings.
_HINTS = {
    'family':'rodina rodiny rodinu rodinou rodinná rodinné rodinný',
    'people':'lidé lidi lidmi', 'group':'skupina skupinu skupinová',
    'children':'děti dětmi dětí', 'child':'dítě dítětem', 'baby':'miminko kojence miminkem',
    'girl':'holka holčička dívka holčičkou', 'boy':'kluk chlapec klukem',
    'woman':'žena ženou ženy', 'man':'muž mužem', 'portrait':'portrét portréty',
    'wedding':'svatba svatbě svatební svatby', 'birthday':'narozeniny narozenin narozeninový',
    'cake':'dort dortem dortu', 'party':'oslava oslavy oslavě',
    'Christmas':'vánoce vánoc vánoční', 'Christmas tree':'stromeček stromečku stromečkem',
    'beach':'pláž pláži pláže', 'sea':'moře moři mořem', 'lake':'jezero jezeře jezera jezerem',
    'river':'řeka řeky řece řekou', 'water':'voda vodě vodu vodou', 'boat':'loď lodě lodi loďka',
    'swan':'labuť labutě labutí', 'duck':'kachna kachny kachničky', 'bird':'pták ptáci ptáky',
    'dog':'pes psa psi psem psy pejsek pejskem', 'cat':'kočka kočku kočkou kočky kotě kocour',
    'horse':'kůň koně koni koňmi', 'animal':'zvíře zvířata zvířaty',
    'mountains':'hory horách horami hor hora horské horský horská horského horském horských',
    'snow':'sníh sněhu sněhem',
    'skiing':'lyže lyžích lyžování lyžemi', 'forest':'les lese lesa lesem',
    'tree':'strom stromem stromě stromy stromů', 'garden':'zahrada zahradě zahrady zahradou',
    'flower':'květina květiny kytka kytky květinami', 'sun':'slunce sluncem',
    'sky':'obloha obloze oblohou', 'clouds':'mraky mraků oblaka',
    'castle':'hrad hradě hradem zámek zámku', 'church':'kostel kostela kostele kostelem',
    'bridge':'most mostě mostem mostu', 'house':'dům domu domem domek',
    'street':'ulice ulici ulicí', 'city':'město města městě', 'tower':'věž věží',
    'train':'vlak vlaku vlakem', 'car':'auto auta autě autem automobil',
    'bicycle':'kolo kole kola cyklista', 'motorcycle':'motorka motorce motorky',
    'airplane':'letadlo letadla letadle', 'swimming pool':'bazén bazénu bazénem',
    'food':'jídlo jídlem večeře oběd', 'restaurant':'restaurace restauraci',
    'table':'stůl stolu stole stolem', 'screenshot':'screenshot obrazovky',
    'red':'červený červená červené červeném červenou', 'blue':'modrý modrá modré modrém modrou',
    'green':'zelený zelená zelené zeleném zelenou', 'yellow':'žlutý žlutá žluté žlutém žlutou',
    'white':'bílý bílá bílé bílém bílou', 'black':'černý černá černé černém černou',
}


def _prompt(text):
    from app.personal_connector_search import _fold
    hints = {_fold(w):key for key,words in _HINTS.items() for w in words.split()}
    tokens = re.findall(r'[^\W\d_]+',_fold(text))
    if 'slunce' in tokens:
        hints.update(zapad='sunset',zapadu='sunset')
    cues = list(dict.fromkeys(hints[t] for t in tokens if t in hints))
    if not cues or any(t in tokens for t in ('bez','zadny','zadne','ne','not','without')):
        return text
    candidate = text + ', ' + ' '.join(cues[:10])
    return candidate if len(candidate) <= 300 else text


def _artifact(name):
    folder = (Path.home() / 'Library/Application Support/SamanthaPhotoLibrary/research'
              / 'siglip2_comparison_20261205/model')
    path = folder / name
    info = path.lstat()
    if (path.resolve() != path or not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
            or info.st_mode & 0o022 or info.st_size > 300 * 1024**2):
        raise ValueError('Unsafe local model')
    with path.open('rb') as handle:
        if hashlib.file_digest(handle, 'sha256').hexdigest() != _FILES[name]:
            raise ValueError('Changed local model')
    return str(path)


def unpack(blob):
    if not isinstance(blob, bytes) or len(blob) != SIZE:
        return None
    values = struct.unpack('<768e', blob)
    # Reject NaN, infinity, zeros and vectors from a different normalization.
    if not .995 <= sum(v*v for v in values) <= 1.005:
        return None
    return values


def score(query, blob):
    vector = unpack(blob)
    if vector is None:
        return None
    return round(max(-1., min(1., sum(a*b for a,b in zip(query, vector, strict=True)))), 5)


def encode(*, images=None, text=None):
    """Bounded isolated runtime shared with local photo research. Never fetch a model."""
    from app.personal_connector import ConnectorError
    from app.photo_library_caption_index import ROOT
    if text is not None:
        if (images is not None or not isinstance(text, str) or not 2 <= len(text.strip()) <= len(text) <= 300
                or any(ord(c) < 32 for c in text)):
            raise ConnectorError('INVALID_ARGUMENTS', 'Zadej krátký slovní popis fotografie.')
        mode, count, raw = 'text', 1, _prompt(text.strip()).encode()
    else:
        if not images or len(images) > BATCH or any(len(rgb) != PIXELS for rgb in images):
            raise ValueError('Invalid photo batch')
        mode, count, raw = 'image', len(images), b''.join(images)
    env = {'HOME': str(Path.home()), 'PATH': '/usr/bin:/bin', 'HF_HUB_OFFLINE':'1',
           'OPENBLAS_NUM_THREADS':'1', 'TOKENIZERS_PARALLELISM':'false'}
    try:
        job = subprocess.run([str(ROOT/'runtime/bin/python'), '-I', '-B', str(Path(__file__).resolve()), mode],
                             input=raw, env=env, capture_output=True, timeout=15 if text else 90, check=True)
        if len(job.stdout) == SIZE * count:
            result = [job.stdout[i:i+SIZE] for i in range(0, len(job.stdout), SIZE)]
            if all(unpack(v) is not None for v in result):
                return result
    except (OSError, subprocess.SubprocessError):
        pass
    raise ConnectorError('SEARCH_INDEX_UNAVAILABLE',
                         'Místní model SigLIP 2 není dostupný nebo neprošel kontrolou. Nic se nestáhlo.')


def _worker(mode):
    import numpy as np
    import onnxruntime as ort
    if mode == 'image':
        raw = sys.stdin.buffer.read(PIXELS * BATCH + 1)
        if not raw or len(raw) % PIXELS:
            raise ValueError
        rgb = np.frombuffer(raw, dtype=np.uint8).reshape((-1, SIDE, SIDE, 3))
        name = 'vision_model_uint8.onnx'
    elif mode == 'text':
        from tokenizers import Tokenizer
        text = sys.stdin.buffer.read(1201).decode('utf-8')
        if not 2 <= len(text) <= 300:
            raise ValueError
        tok = Tokenizer.from_file(_artifact('tokenizer.json'))
        tok.enable_padding(length=64, pad_id=tok.token_to_id('<pad>'), pad_token='<pad>')
        tok.enable_truncation(max_length=64)
        ids = tok.encode(text.lower())
        if len(ids.ids) != 64 or ids.ids[sum(ids.attention_mask)-1] != tok.token_to_id('<eos>'):
            raise ValueError
        inputs = {'input_ids': np.array([ids.ids], dtype=np.int64),
                  'attention_mask': np.array([ids.attention_mask], dtype=np.int64)}
        name = 'text_model_int8.onnx'
    else:
        raise ValueError
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    options.inter_op_num_threads = 1
    model = ort.InferenceSession(_artifact(name), sess_options=options, providers=['CPUExecutionProvider'])
    output = next(o.name for o in model.get_outputs() if len(o.shape) == 2)
    for index in range(len(rgb) if mode == 'image' else 1):
        if mode == 'image':
            pixels = rgb[index].astype('float32') * np.float32(1/127.5) - 1
            feed = {'pixel_values': np.ascontiguousarray(pixels.transpose(2, 0, 1)[None])}
        else:
            feed = {i.name: inputs[i.name] for i in model.get_inputs()}
        v = model.run([output], feed)[0][0]
        norm = float(np.linalg.norm(v))
        if v.shape != (DIM,) or not math.isfinite(norm) or norm <= 0:
            raise ValueError
        sys.stdout.buffer.write((v/norm).astype('<f2').tobytes())


if __name__ == '__main__':
    _worker(sys.argv[1])
