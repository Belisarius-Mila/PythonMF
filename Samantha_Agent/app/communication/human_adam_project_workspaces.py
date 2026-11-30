"""Server-owned project worktrees, pinned bases and independent writer leases.

Inspection is inert. Only explicit connect/open prepares a workspace. Source
WIP is never copied, and this module never resets, rebases or integrates it.
Ownership state lives in Git's common metadata, outside model writable roots.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

from app.codex_appserver import AppServerError
from app.communication.deferred_integration import DeferredIntegrationStore
from app.communication.human_adam_workspace import HumanAdamWorkspaceManager, _git_output, _run_git
from app.communication.session_hub import SessionBusyError
from app.communication.human_adam_workstream_catalog import validate_workstream_catalog
from app.file_persistence import atomic_write_json, exclusive_file_lock, FileLockTimeoutError


@lru_cache(maxsize=1024)
def _content(path: str, identity: tuple) -> str:
    p = Path(path)
    h = hashlib.sha256()
    if stat.S_ISLNK(identity[4]):
        h.update(os.fsencode(os.readlink(p)))
    elif stat.S_ISREG(identity[4]):
        with p.open('rb') as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                h.update(chunk)
    else:
        raise AppServerError('Neobvyklý typ souboru blokuje ověření projektového WIP.')
    return h.hexdigest()


def _identity(path: Path) -> tuple:
    s = path.lstat()
    return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_mode, s.st_ctime_ns


def content_changes(root: Path) -> list[dict[str, str]]:
    """Hash exact worktree/index contents; do not follow changed symlinks."""
    result = _run_git(root, ['status', '--porcelain=v1', '-z', '--untracked-files=all'], optional_locks=False)
    if result.returncode:
        raise AppServerError('Stav projektové kopie nelze ověřit.')
    index = _git_output(root, ['diff', '--cached', '--raw', '--no-abbrev', 'HEAD', '-z'])
    fields = result.stdout.split('\0')
    rows = []
    i = 0
    while i < len(fields) and fields[i]:
        entry = fields[i]; i += 1
        path = entry[3:]
        old = ''
        if 'R' in entry[:2] or 'C' in entry[:2]:
            old = fields[i]; i += 1
        relative = Path(path)
        if relative.is_absolute() or '..' in relative.parts:
            raise AppServerError('Neplatná cesta projektového WIP.')
        target = root / relative
        # A symlink parent could otherwise expose data outside this project.
        if target.parent.resolve() != target.parent.absolute():
            raise AppServerError('Alias v nadřazené složce blokuje ověření WIP.')
        try:
            before = _identity(target)
            digest = _content(str(target), before)
            if before != _identity(target):
                raise AppServerError('Soubor se během ověřování WIP změnil.')
            payload = [path, digest, before[4], index, old]
        except FileNotFoundError:
            payload = [path, 'deleted', index, old]
        rows.append({'status': entry[:2], 'path': path,
                     'content_sha256': hashlib.sha256(json.dumps(payload).encode()).hexdigest()})
    after = _run_git(root, ['status', '--porcelain=v1', '-z', '--untracked-files=all'], optional_locks=False)
    if after.returncode or after.stdout != result.stdout:
        raise AppServerError('Seznam projektových změn se během ověřování změnil.')
    if index != _git_output(root, ['diff', '--cached', '--raw', '--no-abbrev', 'HEAD', '-z']):
        raise AppServerError('Git index se během ověřování WIP změnil.')
    return rows


class ProjectWorkspace(HumanAdamWorkspaceManager):
    def __init__(self, registry, workstream_id: str, legacy=None):
        self.registry = registry
        self.workstream_id = workstream_id
        self.legacy = legacy
        root = legacy.workspace_root if legacy else registry.worktrees / workstream_id
        metadata = registry.state_root / workstream_id / 'workspace.json'
        if root.resolve() != root or metadata.resolve() != metadata:
            raise AppServerError('Projektová cesta ani evidence nesmí být alias.')
        super().__init__(source_repo=registry.source_repo, workspace_root=root,
                         metadata_path=registry.state_root / workstream_id / 'workspace.json')

    @property
    def expected_branch(self):
        return 'main' if self.legacy else 'human-adam/' + self.workstream_id

    def _workspace_index_state(self):
        if self.legacy:
            return self.legacy._workspace_index_state()
        index = self.workspace_root / _git_output(self.workspace_root, ['rev-parse', '--git-path', 'index'])
        if index.is_file():
            return 'ready'
        return 'interrupted' if index.with_name(index.name + '.lock').exists() else 'missing'

    def _metadata(self):
        # Corrupt or aliased evidence must never turn into a fresh adoption.
        if self.metadata_path.is_symlink():
            raise AppServerError('Evidence projektové kopie nesmí být alias.')
        if self.metadata_path.exists():
            try:
                raw = json.loads(self.metadata_path.read_text())
                if not isinstance(raw, dict) or not raw:
                    raise ValueError('invalid metadata')
            except (OSError, ValueError) as exc:
                raise AppServerError('Evidence projektové kopie je poškozená.') from exc
            return raw
        return {}

    def status(self):
        if not self.workspace_root.exists():
            return {**super().status(), 'project_workstream_id': self.workstream_id,
                    'project_workspace': True}
        if self.workspace_root.resolve() != self.workspace_root:
            raise AppServerError('Projektová kopie nesmí být symlink.')
        if self.legacy is None:
            common = Path(_git_output(self.workspace_root, ['rev-parse', '--git-common-dir']))
            common = (self.workspace_root / common).resolve()
            if common != self.registry.common_dir:
                raise AppServerError('Projektová kopie nepatří kanonickému repozitáři.')
        result = self.legacy.status() if self.legacy else super().status()
        if self.legacy is None and result.get('prepared') and result.get('git_index_state') == 'ready':
            # Linked worktrees share canonical Git config, including remotes.
            # Their identity is the common-dir binding above; model turns may
            # edit files, never stage/commit/push through this shared metadata.
            result = {**result, 'shared_git_remote_count':len(result.get('remotes', [])),
                      'remotes':[], 'ok':True,
                      'message':'Projektová kopie sdílí Git úložiště; zápis souborů je oddělený, začlenění zůstává řízené.'}
        metadata = self._metadata()
        binding_ok = (metadata.get('workstream_id') == self.workstream_id
                      and metadata.get('workspace_root') == str(self.workspace_root)
                      and metadata.get('kind') == ('legacy' if self.legacy else 'worktree')
                      and metadata.get('state') == 'ready')
        result = {**result, 'project_workspace': True, 'project_workstream_id': self.workstream_id,
                  'project_binding_ready': binding_ok, 'project_base_head': metadata.get('base_head', ''),
                  'project_migration_required': bool(metadata.get('migration_required')),
                  'label': 'Vlastní projektová pracovní kopie', 'sync_available':False, 'sync_allowed':False}
        if result.get('source_branch') != 'main':
            result['ok'] = False
        if result.get('branch') != self.expected_branch:
            result['ok'] = False
        if metadata and not binding_ok:
            result['ok'] = False
        if binding_ok and result.get('head') != metadata.get('base_head'):
            # Inspection never updates evidence. A verified terminal FF can be
            # acknowledged at explicit prepare or under the next writer lease.
            result['project_base_update_available'] = self.registry.legacy_base_update_ready(self, result, metadata)
            if not result['project_base_update_available']:
                result['ok'] = False
        if result.get('dirty'):
            result['changes'] = content_changes(self.workspace_root)
            result['change_count'] = len(result['changes'])
        return result

    def prepare(self):
        return self.registry.prepare(self.workstream_id)

    def sync_from_main(self, *, confirmed):
        raise AppServerError('Projekt má připnutý základ; jeho aktualizaci řeší řízené začlenění.')


class ProjectWorkspaceRegistry:
    def __init__(self, *, source_repo: Path, catalog, legacy=None, worktrees=None,
                 state_root=None, legacy_active_id=''):
        self.source_repo = Path(source_repo).resolve()
        common = Path(_git_output(self.source_repo, ['rev-parse', '--git-common-dir']))
        self.common_dir = (self.source_repo / common).resolve()
        namespace = hashlib.sha256(str(self.source_repo).encode()).hexdigest()[:16]
        self.worktrees = Path(worktrees or Path.home()/'.codex/worktrees/human-adam-projects'/namespace).absolute()
        self.state_root = Path(state_root or self.common_dir/'human-adam-projects'/namespace).absolute()
        if self.worktrees.resolve() != self.worktrees or self.state_root.resolve() != self.state_root:
            raise AppServerError('Kořeny projektových kopií nesmějí být aliasy.')
        if self.source_repo == self.worktrees or self.source_repo in self.worktrees.parents:
            raise AppServerError('Projektové kopie musí být mimo zdrojový repozitář.')
        self.ids = {r.workstream_id for r in validate_workstream_catalog(catalog) if r.mode != 'archived'}
        self.legacy = dict(legacy or {})
        legacy_roots = [m.workspace_root.resolve() for m in self.legacy.values()]
        if self.source_repo in legacy_roots or len(set(legacy_roots)) != len(legacy_roots):
            raise AppServerError('Původní projektové kopie musejí být samostatné a odlišné od main.')
        self._managers = {}
        # Preserve a pre-upgrade shared WIP in its original directory. Never
        # silently open a clean replacement over that conversation's edits.
        human = self.legacy.get('layer-human-adam-development')
        bindings_path = self.state_root/'legacy_bindings.json'
        if bindings_path.is_symlink():
            raise AppServerError('Evidence původních kopií nesmí být alias.')
        if bindings_path.exists():
            saved = json.loads(bindings_path.read_text())
            available = {'human_adam': human, 'knihovna': self.legacy.get('project-knowledge-library')}
            if not isinstance(saved, dict) or any(k not in self.ids or v not in available or available[v] is None for k,v in saved.items()) or len(set(saved.values())) != len(saved):
                raise AppServerError('Vlastnictví původních kopií nelze ověřit.')
            self.legacy = {k:available[v] for k,v in saved.items()}
        elif human and human.status().get('dirty') and legacy_active_id not in ('', 'layer-human-adam-development', 'project-knowledge-library'):
            if legacy_active_id not in self.ids:
                raise AppServerError('Původní WIP odkazuje na neznámý projekt.')
            self.legacy.pop('layer-human-adam-development')
            self.legacy[legacy_active_id] = human

    def manager(self, workstream_id):
        if workstream_id not in self.ids:
            raise AppServerError('Projekt nemá povolenou pracovní kopii.')
        if workstream_id not in self._managers:
            self._managers[workstream_id] = ProjectWorkspace(self, workstream_id, self.legacy.get(workstream_id))
        return self._managers[workstream_id]

    def wip_store(self, workstream_id):
        if workstream_id not in self.ids:
            raise AppServerError('Neznámý vlastník WIP.')
        return DeferredIntegrationStore(self.state_root/workstream_id/'owned_wip.json')

    def _mkdir(self, path):
        if path.resolve() != path:
            raise AppServerError('Metadata projektu obsahují alias.')
        path.mkdir(parents=True, exist_ok=True, mode=0o700)

    def legacy_base_update_ready(self, manager, state, metadata):
        base, head = metadata.get('base_head', ''), state.get('head', '')
        if (not manager.legacy or not state.get('project_binding_ready') or state.get('dirty')
                or state.get('project_migration_required')
                or state.get('remotes') or state.get('branch') != 'main' or state.get('source_branch') != 'main'
                or self.wip_store(manager.workstream_id).path.exists()
                or not all(isinstance(value, str) and re.fullmatch(r'[a-f0-9]{40}', value) for value in (base, head))):
            return False
        return (_run_git(manager.workspace_root, ['merge-base', '--is-ancestor', base, head]).returncode == 0
                and _run_git(self.source_repo, ['merge-base', '--is-ancestor', head, 'refs/heads/main']).returncode == 0)

    def _adopt_legacy_base(self, manager, state):
        metadata = manager._metadata()
        if state.get('head') != metadata.get('base_head'):
            if not self.legacy_base_update_ready(manager, state, metadata):
                raise AppServerError('Posun projektového základu nelze bezpečně potvrdit.')
            manager._write_metadata({**metadata, 'base_head':state['head'], 'migration_required':False})

    def prepare(self, workstream_id):
        if _git_output(self.source_repo, ["branch", "--show-current"]) != "main":
            raise AppServerError("Projektové kopie lze připravit jen z kanonického main.")
        manager = self.manager(workstream_id)
        self._mkdir(self.state_root)
        with exclusive_file_lock(self.state_root/'prepare'):
            self._mkdir(manager.metadata_path.parent)
            state = manager.status()
            metadata = manager._metadata()
            if metadata.get('state') == 'ready':
                if not state.get('ok') or not state.get('project_binding_ready'):
                    raise AppServerError('Identita projektové kopie se změnila.')
                if manager.legacy and state.get('head') != metadata.get('base_head'):
                    if (manager.metadata_path.parent/'writer.lock').is_symlink():
                        raise AppServerError('Projektový zámek nesmí být alias.')
                    with exclusive_file_lock(manager.metadata_path.parent/'writer', timeout=0):
                        self._adopt_legacy_base(manager, manager.status())
                return manager.status()
            if manager.legacy:
                if not state.get('prepared'):
                    manager.legacy.prepare()
                    state = manager.legacy.status()
                if not state.get('ok') or state.get('remotes') or state.get('branch') != 'main':
                    raise AppServerError('Původní projektová kopie není bezpečně připravená.')
                metadata = {'base_head':state['head'], 'kind':'legacy',
                            'migration_required':bool(state.get('dirty'))}
            else:
                branch = manager.expected_branch
                if metadata and (metadata.get('state') != 'creating'
                        or metadata.get('workstream_id') != workstream_id
                        or metadata.get('workspace_root') != str(manager.workspace_root)
                        or metadata.get('kind') != 'worktree'
                        or not re.fullmatch(r'[0-9a-f]{40}', str(metadata.get('base_head') or ''))):
                    raise AppServerError('Nedokončená evidence neodpovídá této projektové kopii.')
                if not metadata:
                    if manager.workspace_root.exists() or _run_git(self.source_repo, ['show-ref','--verify','refs/heads/'+branch]).returncode == 0:
                        raise AppServerError('Cesta nebo větev projektu již existuje bez vlastní evidence.')
                    base = _git_output(self.source_repo, ['rev-parse','refs/heads/main'])
                    metadata = {'state':'creating','base_head':base,'kind':'worktree',
                                'workstream_id':workstream_id,'workspace_root':str(manager.workspace_root)}
                    manager._write_metadata(metadata)
                    self.worktrees.mkdir(parents=True,exist_ok=True,mode=0o700)
                    result = _run_git(self.source_repo, ['worktree','add','--no-track','-b',branch,str(manager.workspace_root),base],timeout=180)
                    if result.returncode:
                        raise AppServerError('Příprava projektové kopie nedokončená; její stav je zachovaný k ověření.')
                # Recovery of a completed local create before its metadata ACK.
                if not manager.workspace_root.exists():
                    raise AppServerError('Neuzavřená příprava kopie vyžaduje ověření; nevytvářím druhou.')
                if ((manager.workspace_root/Path(_git_output(manager.workspace_root,['rev-parse','--git-common-dir']))).resolve() != self.common_dir
                        or _git_output(manager.workspace_root,['branch','--show-current']) != branch
                        or _git_output(manager.workspace_root,['rev-parse','HEAD']) != metadata['base_head']
                        or _git_output(manager.workspace_root,['status','--porcelain'])):
                    raise AppServerError('Připravenou projektovou kopii nelze bezpečně potvrdit.')
            manager._write_metadata({**metadata,'state':'ready','workstream_id':workstream_id,
                                     'workspace_root':str(manager.workspace_root)})
            if not (self.state_root/'legacy_bindings.json').exists():
                bindings = {k:('knihovna' if k=='project-knowledge-library' else 'human_adam') for k in self.legacy}
                atomic_write_json(self.state_root/'legacy_bindings.json',bindings,indent=2)
            return manager.status()

    @contextmanager
    def write_lease(self, workstream_id, *, recovery=False):
        manager = self.manager(workstream_id)
        try:
            if (manager.metadata_path.parent/'writer.lock').is_symlink():
                raise AppServerError('Projektový zámek nesmí být alias.')
            with exclusive_file_lock(manager.metadata_path.parent/'writer',timeout=0):
                status = manager.status()
                if not recovery:
                    if not status.get('ok') or not status.get('project_binding_ready'):
                        from app.communication.human_adam_work import WorkPreflightError
                        raise WorkPreflightError('project_workspace')
                    if status.get('project_base_update_available'):
                        self._adopt_legacy_base(manager, status)
                yield
        except FileLockTimeoutError as exc:
            raise SessionBusyError('Tuto projektovou kopii už upravuje jiná práce.') from exc
