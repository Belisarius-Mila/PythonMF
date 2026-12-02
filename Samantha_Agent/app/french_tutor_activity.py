"""Coordinate one classroom provider call with the existing release state lock."""
from contextlib import contextmanager
import fcntl
from pathlib import Path
from app.file_persistence import lock_path_for
from app.communication.luna_release import LunaReleaseStore, ACTIVE_STATES
from app.french_tutor_protocol import TutorConflict


def busy(project_root):
    path=lock_path_for(Path(project_root)/'data/private/french_tutor/provider-worker')
    if not path.exists():return False
    with path.open('rb') as handle:
        try:fcntl.flock(handle.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:return True
        fcntl.flock(handle.fileno(),fcntl.LOCK_UN)
    return False


@contextmanager
def admission():
    store=LunaReleaseStore()
    with store.lock():
        job=store.load()
        if job and job['state'] in ACTIVE_STATES:raise TutorConflict('Právě probíhá aktualizace učebny. Rozpracovaný text zachovej.')
        yield
