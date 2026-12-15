"""Non-recursive access to one WhatsApp attachment. No downloads or preview cache."""
from contextlib import contextmanager, ExitStack
from pathlib import Path
import base64
import io
import os
import re
import sqlite3
import stat
import subprocess
import time

from PIL import Image, ImageOps, ImageStat

from app.personal_connector import ConnectorError
from app.personal_connector_groups import STORE, readonly

DATALESS = getattr(stat, 'SF_DATALESS', 0x40000000)


def media_folders(phone, grant):
    if not phone:
        return {grant['jid']}
    # A direct history can contain both an old phone folder and a newer LID folder.
    folders = {phone[1:] + '@s.whatsapp.net'}
    try:
        with readonly((Path.home() / STORE).with_name('ContactsV2.sqlite')) as ab:
            rows = ab.execute("SELECT ZLID FROM ZWAADDRESSBOOKCONTACT WHERE ZPHONENUMBER=? LIMIT 2",
                              (phone,)).fetchall()
            if len(rows) == 1 and re.fullmatch(r'[0-9]+@lid', rows[0][0] or ''):
                lid = rows[0][0]
                back = ab.execute("SELECT ZPHONENUMBER FROM ZWAADDRESSBOOKCONTACT WHERE ZLID=? LIMIT 2",
                                  (lid,)).fetchall()
                if back == [(phone,)]:
                    folders.add(lid)
    except (OSError, sqlite3.Error):
        pass
    return folders


def _stamp(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


@contextmanager
def _parent(relative, folders):
    if not isinstance(relative, str) or len(relative) > 512 or '\x00' in relative or '\\' in relative:
        raise ValueError()
    parts = relative.split('/')
    if (len(parts) != 5 or parts[0] != 'Media' or parts[1] not in folders
            or any(part in ('', '.', '..') for part in parts)):
        raise ValueError()
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    # Anchor every component under the fixed account root, even during concurrent renames.
    with ExitStack() as stack:
        fd = os.open(Path.home(), flags)
        stack.callback(os.close, fd)
        for part in (*Path(STORE).parent.parts, 'Message', *parts[:-1]):
            fd = os.open(part, flags, dir_fd=fd)
            stack.callback(os.close, fd)
        yield fd, parts[-1]


def local_stamp(relative, size, folders):
    """Metadata only. Never open unavailable files just to list their records."""
    try:
        with _parent(relative, folders) as (parent, leaf):
            info = os.stat(leaf, dir_fd=parent, follow_symlinks=False)
            if (stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size == size and size > 0
                    and info.st_uid == os.getuid() and not getattr(info, 'st_flags', 0) & DATALESS):
                return _stamp(info)
    except (OSError, ValueError):
        pass
    return None


def _changed():
    raise ConnectorError('MEDIA_CHANGED', 'Příloha se změnila nebo už není dostupná. Vyhledej ji znovu.')


@contextmanager
def checked_file(relative, size, folders, expected):
    try:
        with _parent(relative, folders) as (parent, leaf):
            fd = os.open(leaf, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
            with os.fdopen(fd, 'rb') as source:
                if not expected or _stamp(os.fstat(fd)) != expected:
                    _changed()
                yield source
                if _stamp(os.fstat(fd)) != expected or local_stamp(relative, size, folders) != expected:
                    _changed()
    except ConnectorError:
        raise
    except (OSError, ValueError):
        _changed()


def _jpeg(image):
    clean = image.convert('RGB')
    clean.info.clear()
    clean.thumbnail((960, 720), Image.Resampling.LANCZOS)
    for quality in (82, 67, 50, 35, 25):
        out = io.BytesIO()
        clean.save(out, format='JPEG', optimize=True, quality=quality)
        if out.tell() <= 64 * 1024:
            return {'mime_type':'image/jpeg','data':base64.b64encode(out.getvalue()).decode('ascii')}
        clean.thumbnail((int(clean.width * .85), int(clean.height * .85)))
    raise ConnectorError('RESOURCE_LIMIT', 'Náhled je příliš velký.')


def _ffmpeg():
    for path in ('/opt/homebrew/bin/ffmpeg', '/usr/local/bin/ffmpeg', '/usr/bin/ffmpeg'):
        if Path(path).is_file() and os.access(path, os.X_OK):
            return path
    raise ConnectorError('PREVIEW_UNAVAILABLE', 'Pro náhledy videí chybí místní FFmpeg.')


def _frame(executable, source, seconds, timeout):
    # The mov demuxer can read ONLY the already checked descriptor. No filenames,
    # URL fetching, external media tracks, inherited API environment or audio.
    fd = source.fileno()
    source.seek(0)
    args = [executable, '-nostdin', '-v', 'error', '-threads', '1', '-filter_threads', '1',
            '-max_alloc', '134217728', '-protocol_whitelist', 'fd', '-f', 'mov',
            '-enable_drefs', '0', '-use_absolute_path', '0', '-ss', f'{seconds:.3f}',
            '-fd', str(fd), '-i', 'fd:', '-map', '0:v:0', '-an', '-sn', '-dn', '-frames:v', '1',
            '-vf', 'scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2',
            '-pix_fmt', 'rgb24', '-threads', '1', '-f', 'rawvideo', 'pipe:1']
    completed = subprocess.run(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL, pass_fds=(fd,), env={'PATH':'/usr/bin:/bin'},
                               timeout=timeout, check=False)
    if completed.returncode or len(completed.stdout) != 320 * 180 * 3:
        return None
    return Image.frombytes('RGB', (320, 180), completed.stdout)


def _video(source, duration):
    ffmpeg = _ffmpeg()
    deadline = time.monotonic() + 10
    samples = []
    # Keep one representative frame per time segment. Prefer a second sample
    # when the first is nearly blank, e.g. a fade in the family recording.
    for fraction in ((.08, .35, .63, .90) if duration and duration >= 2 else (0,)):
        best = None
        for offset in (0, .05):
            left = deadline - time.monotonic()
            if left <= 0:
                break
            seconds = round((duration or 0) * (fraction + offset), 3)
            frame = _frame(ffmpeg, source, seconds, min(left, 4))
            if frame is None:
                continue
            score = ImageStat.Stat(frame.convert('L')).stddev[0]
            if best is None or score > best[0]:
                best = (score, seconds, frame)
            if score >= 10 or not duration:
                break
        if best:
            samples.append(best)
    if not samples:
        raise ValueError()
    columns = min(2, len(samples))
    sheet = Image.new('RGB', (columns * 320, ((len(samples) + 1) // 2) * 180))
    for index, (_, _, frame) in enumerate(samples):
        sheet.paste(frame, ((index % columns) * 320, (index // columns) * 180))
    return {'preview':_jpeg(sheet), 'frame_seconds':[t for _, t, _ in samples]}


def make_preview(source, kind, duration):
    try:
        if kind == 'video':
            return _video(source, duration)
        if kind == 'photo':
            with Image.open(source, formats=('JPEG', 'PNG', 'WEBP', 'HEIF')) as original:
                if original.width * original.height > 32_000_000:
                    raise ConnectorError('RESOURCE_LIMIT', 'Fotografie je pro náhled příliš velká.')
                original.thumbnail((960, 960))
                return {'preview':_jpeg(ImageOps.exif_transpose(original))}
    except ConnectorError:
        raise
    except (ValueError, OSError, Image.DecompressionBombError, subprocess.SubprocessError):
        pass
    raise ConnectorError('PREVIEW_UNAVAILABLE', 'Náhled této přílohy nelze bezpečně vytvořit.')
