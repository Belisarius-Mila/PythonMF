"""Durable, confirmed project integration; original working files stay preserved.

Only POST/explicit execution starts work. GET is an inert projection. Each
candidate merges a frozen owned snapshot with the then-current main, runs the
normal validation policy and advances main only by fast-forward. Publication
uses the unchanged registered release path and shares its freeze lock.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import threading
import time
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from app.codex_appserver import AppServerError
from app.communication.checkpoint_quality_gate import GateEvidence, DEFAULT_GATE_TIMEOUT_SECONDS
from app.communication.validation_policy import POLICY_VERSION, validation_environment
from app.communication.deferred_integration import change_fingerprint
from app.communication.git_runtime import GIT_EXECUTABLE
from app.communication.human_adam_turn_completion import TurnCompletionMetadata
from app.communication.human_adam_workspace import HumanAdamWorkspaceManager
from app.communication.human_adam_workstream_memory import WorkstreamMemoryRegistry
from app.communication.luna_release import LunaReleaseStore, ACTIVE_STATES
from app.communication.simple_main_checkpoint import (
    SimpleMainCheckpointRequest, CheckpointStatusProjection, _safe_request,
    _validate_change_rows, _memory_path, _update_active_project_row, _replace_current_status,
)
from app.file_persistence import atomic_write_json, atomic_write_text, exclusive_file_lock, FileLockTimeoutError

ID = re.compile(r'[0-9a-f]{32}')
HEAD = re.compile(r'[0-9a-f]{40}')
WAITING = {'queued', 'waiting_main', 'waiting_release'}
RUNNING = {'preparing', 'validating', 'applying'}
TERMINAL = {'completed', 'conflict', 'stale', 'failed', 'attention'}
LABELS = {'queued':'Zařazeno do fronty', 'waiting_main':'Čeká na čistý main',
          'waiting_release':'Čeká na uzavření vydání', 'preparing':'Připravuji sloučení',
          'validating':'Ověřuji kandidáta', 'applying':'Přebírám do main',
          'completed':'Začleněno do main', 'conflict':'Konflikt zachován k vyřešení',
          'stale':'Práce se od potvrzení změnila', 'failed':'Ověření neprošlo',
          'attention':'Je nutná servisní kontrola'}


class IntegrationError(AppServerError):
    pass


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def _git(root, args, *, data=None, env=None, allow_failure=False):
    environment = dict(os.environ, GIT_LITERAL_PATHSPECS='1', GIT_OPTIONAL_LOCKS='0')
    if env:
        environment.update(env)
    result = subprocess.run([GIT_EXECUTABLE, '-C', str(root), *args], input=data,
                            capture_output=True, env=environment, timeout=180)
    if result.returncode and not allow_failure:
        raise IntegrationError('Git operace integrační fronty neprošla; původní práce je zachovaná.')
    return result


def _text(root, *args, **kwargs):
    return _git(root, list(args), **kwargs).stdout.decode().strip()


def _ancestor(root, old, new):
    return bool(HEAD.fullmatch(old) and HEAD.fullmatch(new)
                and _git(root, ['merge-base','--is-ancestor',old,new], allow_failure=True).returncode == 0)


def run_candidate_validation(*, workspace, validation_base, log_path):
    """Run the registered policy in a fresh process from the frozen candidate.

    A long-lived Cockpit may have an older test registry loaded. The candidate
    gets the same policy entrypoint, never caller-selected tests or skip flags.
    """
    bootstrap = (
        "import json,sys; from pathlib import Path; "
        "sys.path.insert(0,sys.argv[1]); "
        "from app.communication.checkpoint_quality_gate import run_checkpoint_quality_gate; "
        "from app.communication.human_adam_workspace import HumanAdamWorkspaceManager; "
        "w=HumanAdamWorkspaceManager(source_repo=Path(sys.argv[2]),workspace_root=Path(sys.argv[3])); "
        "e=run_checkpoint_quality_gate(workspace=w,validation_base=sys.argv[4],log_path=Path(sys.argv[5])); "
        "print(json.dumps(e.public_dict()))"
    )
    result = subprocess.run([sys.executable,'-c',bootstrap,str(workspace.project_root),
        str(workspace.source_repo),str(workspace.workspace_root),validation_base,str(log_path)],
        cwd=workspace.project_root,env=validation_environment(),capture_output=True,text=True,
        timeout=DEFAULT_GATE_TIMEOUT_SECONDS+60)
    if result.returncode:
        raise IntegrationError('Programová brána kandidáta neprošla; podrobný log zůstal u jeho účtenky.')
    try:
        return GateEvidence(**json.loads(result.stdout))
    except (ValueError,TypeError) as exc:
        raise IntegrationError('Kandidátní brána nevrátila platnou účtenku.') from exc


class ProjectIntegrationQueue:
    def __init__(self, registry, *, memory=None, root=None, release_store=None,
                 gate=None, completion_callback=None):
        self.registry = registry
        self.memory = memory or WorkstreamMemoryRegistry()
        self.root = Path(root or registry.state_root/'integration')
        self.candidates = registry.worktrees/'integration-candidates'
        self.release_store = release_store or LunaReleaseStore(
            registry.source_repo/'Samantha_Agent/data/private/communication/luna_release')
        self.gate = gate or run_candidate_validation
        self.completion_callback = completion_callback
        if self.root.resolve() != self.root:
            raise IntegrationError("Kořen integrační fronty nesmí být alias.")
        self._thread = None
        self._thread_lock = threading.Lock()

    def _path(self, identity):
        if not ID.fullmatch(str(identity)):
            raise IntegrationError('Neplatná identita integrační práce.')
        return self.root/(identity+'.json')

    def load(self, identity):
        path = self._path(identity)
        if path.is_symlink() or self.root.resolve() != self.root:
            raise IntegrationError('Evidence fronty nesmí být alias.')
        try:
            job = json.loads(path.read_text())
            if (job['schema'] != 1 or job['id'] != identity or job['workstream_id'] not in self.registry.ids
                    or job['state'] not in WAITING | RUNNING | TERMINAL
                    or not HEAD.fullmatch(job['base_head'])
                    or not re.fullmatch(r'[0-9a-f]{64}', job['fingerprint'])
                    or job['request']['workstream_id'] != job['workstream_id']):
                raise ValueError('invalid job')
            for name in ('snapshot', 'checkpoint_head', 'main_head'):
                if job.get(name) and not HEAD.fullmatch(job[name]):
                    raise ValueError('invalid head')
            return job
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise IntegrationError('Integrační účtenku nelze ověřit.') from exc

    def jobs(self, workstream_id=None):
        result = [self.load(p.stem) for p in self.root.glob('*.json') if ID.fullmatch(p.stem)]
        result.sort(key=lambda j:(j['created_ns'],j['id']))
        return [j for j in result if workstream_id is None or j['workstream_id'] == workstream_id]

    def _write(self, job, **updates):
        job = {**job, **updates, 'updated_at':datetime.now().astimezone().isoformat()}
        if self.root.resolve() != self.root:
            raise IntegrationError('Kořen fronty nesmí být alias.')
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        atomic_write_json(self._path(job['id']), job, ensure_ascii=False, indent=2)
        return job

    def _last_integrated(self, workstream_id, base_head):
        for job in reversed(self.jobs(workstream_id)):
            if job['state'] == 'completed' and job['base_head'] == base_head and job.get('snapshot'):
                if not _ancestor(self.registry.source_repo, job['checkpoint_head'],
                                 _text(self.registry.source_repo, 'rev-parse','HEAD')):
                    raise IntegrationError('Historie main už nedokládá předchozí začlenění.')
                return job
        return None

    def current(self, workstream_id, status):
        """No files/locks/threads are created by this projection."""
        rows = self.jobs(workstream_id)
        matching = [j for j in rows if j['base_head'] == status.get('head')
                    and j['fingerprint'] == change_fingerprint(status['changes'])] if status.get('dirty') else []
        job = matching[-1] if matching else next((j for j in reversed(rows) if j.get('snapshot')==status.get('head')), None)
        if job is None:
            return None
        public = {k:job.get(k) for k in ('id','state','checkpoint_head','conflict_count','reason')}
        if job['state'] in RUNNING and not self.worker_alive():
            public['state'] = 'attention'  # GET never recovers or repeats a write.
        public['label'] = LABELS[public['state']]
        public['active'] = public['state'] in RUNNING or public['state'] == 'queued' and (
            self.worker_alive() or self._thread is not None and self._thread.is_alive())
        public['retry_allowed'] = public['state'] in WAITING and not public['active']
        return public

    def worker_alive(self):
        path = self.root/'worker.lock'
        if not path.exists():
            return False
        if path.is_symlink():
            raise IntegrationError('Zámek fronty nesmí být alias.')
        import fcntl
        with path.open('rb') as handle:
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return True
            fcntl.flock(handle, fcntl.LOCK_UN)
        return False

    def _owner(self, job):
        workspace = self.registry.manager(job['workstream_id'])
        status = workspace.status()
        if (not status.get('ok') or not status.get('project_binding_ready')
                or status.get('project_migration_required') or status.get('head') != job['base_head']):
            raise IntegrationError('Vlastní projektová kopie už neodpovídá potvrzené práci.')
        marker = self.registry.wip_store(job['workstream_id']).verify_owned(
            workstream_id=job['workstream_id'], workspace_status=status,
            project_workspace=True, allow_source_ahead=True)
        if (marker.client_message_id != job['client_message_id']
                or marker.change_fingerprint != job['fingerprint']
                or _digest(asdict(marker)) != job['marker_digest']):
            raise IntegrationError('Vlastnictví nebo obsah se po zařazení do fronty změnily.')
        return workspace, status

    def find_scope(self, scope):
        if (not isinstance(scope,dict) or not {'workstream_id','client_message_id','operation_id','revision'}.issubset(scope)
                or set(scope)-{'workstream_id','client_message_id','operation_id','revision','retry_of'}):
            raise IntegrationError('Potvrzení nemá přesný projektový rozsah.')
        if scope['workstream_id'] not in self.registry.ids:
            raise IntegrationError('Neznámý projekt potvrzení.')
        for job in reversed(self.jobs(scope['workstream_id'])):
            if job.get('retry_of') != scope.get('retry_of'):
                continue
            if (job['client_message_id'] == scope['client_message_id']
                    and job['parent_work']['operation_id'] == scope['operation_id']
                    and job['marker_digest'] == scope['revision']):
                return job
        return None

    def enqueue(self, *, workstream_id, proof, metadata, retry_of=None):
        """Caller proves an exact terminal work/thread/turn in the server journal."""
        if not isinstance(metadata, TurnCompletionMetadata) or not proof:
            raise IntegrationError('Chybí ověřená původní práce nebo dokončovací údaje.')
        workspace = self.registry.manager(workstream_id)
        with self.registry.write_lease(workstream_id):
            status = workspace.status()
            marker = self.registry.wip_store(workstream_id).verify_owned(
                workstream_id=workstream_id, workspace_status=status,
                project_workspace=True, allow_source_ahead=True)
            if (proof.get('workstream_id') != workstream_id
                    or proof.get('client_message_id') != marker.client_message_id
                    or not proof.get('operation_id') or not proof.get('thread_id')):
                raise IntegrationError('Potvrzení nepatří této projektové práci.')
            _validate_change_rows(workspace, status['changes'])
            binding = self.memory.binding(workstream_id)
            _memory_path(workspace.canonical_project_root, binding.tvbcp_relative_path,kind='tvbcp')
            request = _safe_request(SimpleMainCheckpointRequest(workstream_id=workstream_id,
                commit_message=metadata.commit_message, summary=metadata.summary,
                next_step=metadata.next_step, decision=metadata.decision,
                proposed_next_steps=metadata.proposed_next_steps,
                handoff_relative_path=binding.handoff_relative_path, tvbcp_relative_path=binding.tvbcp_relative_path,
                handoff_initial_content=self.memory.initial_handoff(binding),
                tvbcp_initial_content=self.memory.initial_tvbcp(binding)))
            marker_digest = _digest(asdict(marker))
            if retry_of is not None:
                previous = self.load(retry_of)
                if (previous['workstream_id'] != workstream_id or previous['marker_digest'] != marker_digest
                        or previous['state'] != 'attention' or previous.get('reason') not in
                        {'main_changed_during_validation','release_started_during_validation'}
                        or previous.get('checkpoint_head') and _ancestor(self.registry.source_repo,
                            previous['checkpoint_head'],_text(self.registry.source_repo,'rev-parse','HEAD'))):
                    raise IntegrationError('Nový kandidát není potvrzenou opravou známého před-aplikačního stavu.')
            identity = _digest([workstream_id, marker.client_message_id, marker_digest, asdict(request),retry_of])[:32]
            with exclusive_file_lock(self.root/'state'):
                if self._path(identity).exists():
                    job = self.load(identity)
                    if job['state'] in {'waiting_main','waiting_release'}:
                        job = self._write(job, state='queued')
                    return job
                job = {'schema':1, 'id':identity, 'workstream_id':workstream_id, 'state':'queued',
                       'created_ns':time.time_ns(), 'base_head':status['head'],
                       'client_message_id':marker.client_message_id, 'fingerprint':marker.change_fingerprint,
                       'marker_digest':marker_digest, 'parent_work':dict(proof), 'request':asdict(request), 'retry_of':retry_of}
                return self._write(job)

    def _release_frozen(self):
        # Do not use status(): it may mutate stale release receipts.
        jobs = [self.release_store.load(path.stem) for path in self.release_store.root.glob('*.json')
                if ID.fullmatch(path.stem)]
        # A requested operation may still be running, regardless of older proof.
        if any(job['state'] in ACTIVE_STATES or any(job.get(k) == 'requested'
               for k in ('push_state', 'deployment_state')) for job in jobs):
            return True
        uncertain = [job for job in jobs if any(job.get(k) == 'uncertain'
                     for k in ('push_state', 'deployment_state'))]
        if not uncertain:
            return False
        confirmed = sorted((job for job in jobs if job['state'] == 'completed'
            and job.get('pushed') is True and job.get('deployed') is True
            and job.get('push_state') in {'confirmed', 'already_aligned'}
            and job.get('deployment_state') == 'confirmed'
            and job.get('verification', {}).get('state') == 'deployed'
            and job.get('verification', {}).get('main_head') == job.get('target_head')),
            key=lambda job: job.get('created_at', ''), reverse=True)
        main = _text(self.registry.source_repo, 'rev-parse', 'refs/heads/main')
        ancestry = {}
        def ancestor(left, right):
            if not HEAD.fullmatch(str(left)) or not HEAD.fullmatch(str(right)):
                return False
            key = left, right
            if key not in ancestry:
                ancestry[key] = _ancestor(self.registry.source_repo, left, right)
            return ancestry[key]
        def release_time(value):
            parsed = datetime.fromisoformat(value)
            if parsed.tzinfo is None or parsed.utcoffset() is None:
                raise ValueError('Release evidence needs an aware timestamp.')
            return parsed
        for job in uncertain:
            late = self.release_store.pages_verification(job)
            if late and ancestor(job.get('target_head'), main):
                continue
            # Preserve the old uncertainty. Only a later, fully confirmed release
            # of the same target containing it can supersede its integration lock.
            if job['state'] != 'attention' or job.get('phase') != 'done':
                return True
            try:
                old_time = release_time(job['updated_at'])
                superseded = any(new.get('deployment_target') == job.get('deployment_target')
                    and bool(job.get('deployment_target'))
                    and release_time(new['created_at']) > old_time
                    and ancestor(new.get('target_head'), main)
                    and ancestor(job.get('target_head'), new.get('target_head'))
                    for new in confirmed)
            except (KeyError, TypeError, ValueError):
                return True
            if not superseded:
                return True
        return False

    def _main(self):
        source = self.registry.source_repo
        if _text(source, 'branch','--show-current') != 'main':
            raise IntegrationError('Zdrojový repozitář není na main.')
        if _text(source, 'status','--porcelain=v1','--untracked-files=all'):
            return None
        return _text(source, 'rev-parse','HEAD')

    def _snapshot(self, job, workspace, status):
        directory = self.root/job['id']; directory.mkdir(mode=0o700, exist_ok=True)
        index = directory/'snapshot-index'
        if index.exists() or index.is_symlink():
            raise IntegrationError('Původní příprava už zanechala index; neopakuji neověřený krok.')
        environment = {'GIT_INDEX_FILE':str(index)}
        _text(workspace.workspace_root, 'read-tree',job['base_head'], env=environment)
        paths = [row['path'] for row in status['changes']]
        for path in paths:
            if (workspace.workspace_root/path).is_symlink():
                raise IntegrationError('Checkpoint nepřebírá symlinkové soubory.')
        _text(workspace.workspace_root, 'add','--',*paths, env=environment)
        tree = _text(workspace.workspace_root,'write-tree',env=environment)
        self._owner(job)  # Verify bytes/index before a durable snapshot is accepted.
        previous = self._last_integrated(job['workstream_id'], job['base_head'])
        parent = previous['snapshot'] if previous else job['base_head']
        snapshot = _text(workspace.workspace_root, '-c','user.name=Samantha',
            '-c','user.email=checkpoint@samantha.local','commit-tree',tree,'-p',parent,
            data=(job['request']['commit_message']+'\n\nHuman-Adam-Project: '+job['id']+'\n').encode())
        ref = 'refs/human-adam/integration/'+job['id']
        _text(workspace.workspace_root, 'update-ref',ref,snapshot,'0'*40)
        if workspace.legacy:
            _text(self.registry.source_repo, 'fetch','--no-tags','--no-write-fetch-head',
                  str(workspace.workspace_root),ref+':'+ref)
        job.update(paths=paths, original_index_digest=hashlib.sha256(
            _git(workspace.workspace_root,['ls-files','--stage','-z']).stdout).hexdigest(),
            snapshot_index_digest=hashlib.sha256(
            _git(workspace.workspace_root,['ls-files','--stage','-z'],env=environment).stdout).hexdigest())
        return snapshot, parent

    def _candidate_memory(self, job, candidate):
        request = _safe_request(SimpleMainCheckpointRequest(**job['request']))
        timestamp = datetime.now(ZoneInfo('Europe/Prague')).strftime('%Y-%m-%d %H:%M %Z')
        # This is a candidate record: it does not claim publication or tests
        # before they actually run. Its final gate receipt is server-owned.
        entry = (f'\n\n## {timestamp} — Projektové začlenění\n\nHotovo: {request.summary}\n'
                 f'Rozhodnutí: {request.decision or "Bez nového kanonického rozhodnutí."}\n'
                 f'Další krok: {request.next_step}\nNavrhované další kroky: '
                 + ('; '.join(request.proposed_next_steps) or 'Podle platného plánu.')
                 + f'\nTechnický důkaz: integrační účtenka {job["id"]}; původní práce a obsah jsou pevně svázané. '
                   'Tento zápis sám nepotvrzuje push ani nasazení.\n')
        paths = []
        for kind, relative, initial in [('handoff',request.handoff_relative_path,request.handoff_initial_content),
                                       ('tvbcp',request.tvbcp_relative_path,request.tvbcp_initial_content)]:
            path = _memory_path(candidate.project_root, relative, kind=kind, allow_missing=bool(initial) and kind=='handoff')
            content = path.read_text() if path.exists() else initial
            current = (f'## Aktuální stav — {request.summary}\n\nDatum: {timestamp}\n'
                       f'Pracovní proud: {job["workstream_id"]}\nHotovo: {request.summary}\n'
                       f'Další krok: {request.next_step}\nTechnický důkaz: integrační účtenka {job["id"]}. '
                       'Publikace a nasazení vyžadují samostatný důkaz.\n')
            atomic_write_text(path, _replace_current_status(content,
                '<!-- SAMANTHA_CURRENT_STATUS_START -->\n'+current+'<!-- SAMANTHA_CURRENT_STATUS_END -->')+entry)
            paths.append(path.relative_to(candidate.workspace_root).as_posix())
        active = candidate.project_root/'memory/ACTIVE_PROJECTS.md'
        content, _ = _update_active_project_row(active.read_text(), workstream_id=job['workstream_id'],
            timestamp=timestamp, projection=CheckpointStatusProjection((request.summary,),
                ('Publikace a nasazení mají vlastní potvrzení.',), (), request.next_step))
        atomic_write_text(active, content)
        paths.append(active.relative_to(candidate.workspace_root).as_posix())
        return paths

    def _completed(self, job, **fields):
        job = self._write(job, state='completed', **fields)
        if self.completion_callback is not None:
            try:
                self.completion_callback(job)
            except (AppServerError, OSError, ValueError):
                job = self._write(job,completion_status_persisted=False)
        return job

    def _finalize_owner(self, job):
        """Advance only Git base/index; never checkout/reset working files.

        A crash may leave the branch, index or binding individually advanced.
        Frozen index hashes and a fresh private-index tree prove that recovery
        preserves exactly the same working bytes before finishing those steps.
        """
        workspace = self.registry.manager(job['workstream_id'])
        head = _text(workspace.workspace_root,'rev-parse','HEAD')
        metadata = workspace._metadata()
        if (metadata.get('workstream_id') != job['workstream_id']
                or metadata.get('workspace_root') != str(workspace.workspace_root)
                or metadata.get('state') != 'ready'
                or metadata.get('kind') != ('legacy' if workspace.legacy else 'worktree')
                or metadata.get('base_head') not in {job['base_head'],job['snapshot']}):
            raise IntegrationError('Vazba projektové kopie se během obnovy změnila.')
        if (metadata.get('integrated_job_id') == job['id'] and head == job['snapshot']
                and metadata.get('base_head') == head):
            store = self.registry.wip_store(job['workstream_id'])
            if store.path.exists() and _digest(asdict(store.load())) == job['marker_digest']:
                store.clear(client_message_id=job['client_message_id'])
            return self._completed(job,owner_finalized=True)
        if head not in {job['base_head'],job['snapshot']}:
            return self._write(job,state='attention',reason='owner_head_changed')
        if _text(workspace.workspace_root,'branch','--show-current') != workspace.expected_branch:
            return self._write(job,state='attention',reason='owner_branch_changed')
        if head == job['base_head']:
            self._owner(job)
        else:
            marker = self.registry.wip_store(job['workstream_id']).load()
            if _digest(asdict(marker)) != job['marker_digest']:
                raise IntegrationError('Původní vlastnictví se během obnovy změnilo.')
        current_index = hashlib.sha256(_git(workspace.workspace_root,['ls-files','--stage','-z']).stdout).hexdigest()
        if current_index not in {job['original_index_digest'],job['snapshot_index_digest']}:
            raise IntegrationError('Index se během obnovy změnil.')
        rows = _git(workspace.workspace_root,['status','--porcelain=v1','-z','--untracked-files=all']).stdout.decode().split('\0')
        if any(row and row[3:] not in job['paths'] for row in rows):
            raise IntegrationError('Kopie obsahuje nové nepotvrzené změny.')
        verify = self.root/job['id']/('verify-index-'+str(time.time_ns()))
        env = {'GIT_INDEX_FILE':str(verify)}
        _text(workspace.workspace_root,'read-tree',job['base_head'],env=env)
        _text(workspace.workspace_root,'add','--',*job['paths'],env=env)
        if _text(workspace.workspace_root,'write-tree',env=env) != _text(
                workspace.workspace_root,'rev-parse',job['snapshot']+'^{tree}'):
            raise IntegrationError('Pracovní obsah už neodpovídá začleněnému snapshotu.')
        if head == job['base_head']:
            _text(workspace.workspace_root,'update-ref','refs/heads/'+workspace.expected_branch,
                  job['snapshot'],job['base_head'])
        _text(workspace.workspace_root,'read-tree',job['snapshot'])
        workspace._write_metadata({**metadata,'base_head':job['snapshot'],'integrated_job_id':job['id']})
        self.registry.wip_store(job['workstream_id']).clear(client_message_id=job['client_message_id'])
        if workspace.status().get('dirty'):
            return self._write(job,state='attention',reason='owner_changed_after_finalization')
        return self._completed(job,owner_finalized=True)

    def process(self, identity):
        """One exact durable job. Interrupted mutations are never blindly replayed."""
        with exclusive_file_lock(self.root/'worker', timeout=0):
            return self._process(identity)

    def _process(self, identity):
        job = self.load(identity)
        if job['state'] == 'completed':
            return job
        if job['state'] in {'applying','attention'} and job.get('checkpoint_head') and _ancestor(
                self.registry.source_repo, job['checkpoint_head'], _text(self.registry.source_repo,'rev-parse','HEAD')):
            with self.registry.write_lease(job['workstream_id'], recovery=True):
                return self._finalize_owner(job)
        if job['state'] not in WAITING:
            return self._write(job, state='attention') if job['state'] in RUNNING else job
        with self.registry.write_lease(job['workstream_id']):
            try:
                workspace, status = self._owner(job)
            except AppServerError:
                return self._write(job, state='stale')
            if self._release_frozen():
                return self._write(job, state='waiting_release')
            main = self._main()
            if not main:
                return self._write(job, state='waiting_main')
            job = self._write(job, state='preparing', main_head=main)
            try:
                snapshot, parent = self._snapshot(job, workspace, status)
                job = self._write(job, snapshot=snapshot, patch_base=parent)
                if _text(self.registry.source_repo,'rev-parse',snapshot+'^{tree}') == _text(
                        self.registry.source_repo,'rev-parse',parent+'^{tree}'):
                    return self._write(job, state='attention', reason='snapshot_has_no_delta')
                root = self.candidates/job['id']
                if root.exists() or root.is_symlink():
                    raise IntegrationError('Kandidátní kopie už existuje; nic nepřepisuji.')
                self.candidates.mkdir(parents=True, exist_ok=True)
                _text(self.registry.source_repo, 'worktree','add','--no-track','-b',
                      'human-adam/integration-'+job['id'],str(root),main)
                patch = _git(self.registry.source_repo,['diff','--binary','--full-index',parent,snapshot]).stdout
                applied = _git(root,['apply','--3way','--index','--binary','--whitespace=nowarn'],data=patch,allow_failure=True)
                if applied.returncode:
                    conflicts = _text(root,'diff','--name-only','--diff-filter=U','-z').split('\0')
                    return self._write(job,state='conflict',conflict_count=len([p for p in conflicts if p]))
                candidate = HumanAdamWorkspaceManager(source_repo=self.registry.source_repo,workspace_root=root,
                    metadata_path=self.root/job['id']/'candidate.json')
                memory_paths = self._candidate_memory(job,candidate)
                changes = _git(root,['status','--porcelain=v1','-z','--untracked-files=all']).stdout.decode().split('\0')
                paths = [row[3:] for row in changes if row]
                for path in paths:
                    if not candidate.checkpoint_path_allowed(path) or (root/path).is_symlink():
                        raise IntegrationError('Kandidát obsahuje blokovanou cestu.')
                _text(root,'add','--',*sorted(set(paths+memory_paths)))
                expected_tree = _text(root,'write-tree')
                job = self._write(job,state='validating')
                gate = self.gate(workspace=candidate,validation_base=main,
                                 log_path=self.root/job['id']/'validation.log')
                if (not gate.passed or gate.test_count < 1 or not re.fullmatch(r"[0-9a-f]{64}", gate.receipt_id)
                        or gate.policy_version != POLICY_VERSION):
                    raise IntegrationError('Kandidátní validace neprošla.')
                self._owner(job)
                if expected_tree != _text(root,'write-tree') or _text(root,'diff','--name-only'):
                    raise IntegrationError('Kandidát se během ověřování změnil.')
                checkpoint = _text(root,'-c','user.name=Samantha','-c','user.email=checkpoint@samantha.local',
                    'commit-tree',expected_tree,'-p',main,'-p',snapshot,
                    data=(job['request']['commit_message']+'\n\nHuman-Adam-Integration: '+job['id']+'\n').encode())
                _text(root,'update-ref','HEAD',checkpoint,main)
                job = self._write(job,checkpoint_head=checkpoint,gate=gate.public_dict())
                # Same state lock as start_release: either this FF wins first,
                # or a frozen active release blocks it. Never change a release head.
                with self.release_store.lock():
                    if self._release_frozen():
                        return self._write(job,state='attention',reason='release_started_during_validation')
                    if self._main() != main:
                        return self._write(job,state='attention',reason='main_changed_during_validation')
                    self._owner(job)
                    job = self._write(job,state='applying')
                    _text(self.registry.source_repo,'merge','--ff-only',checkpoint)
                    if (_text(self.registry.source_repo,'rev-parse','HEAD') != checkpoint
                            or self._main() != checkpoint):
                        return self._write(job,state='attention',reason='main_changed_after_apply')
                    return self._finalize_owner(job)
            except (AppServerError, OSError, ValueError, subprocess.SubprocessError):
                # Persist the phase, never retry an uncertain main mutation.
                return self._write(job,state='attention' if job['state']=='applying' else 'failed')

    def start(self):
        """Called by an authorized POST only, never from import/GET/reconnect."""
        with self._thread_lock:
            if self._thread is not None and self._thread.is_alive():
                return
            self._thread = threading.Thread(target=self._drain, name='project-integration', daemon=True)
            self._thread.start()

    def _drain(self):
        try:
            with exclusive_file_lock(self.root/'worker', timeout=0):
                while True:
                    jobs = [j for j in self.jobs() if j['state']=='queued']
                    if not jobs:
                        return
                    try:
                        self._process(jobs[0]['id'])
                    except (AppServerError, OSError, ValueError):
                        self._write(jobs[0], state='attention')
        except FileLockTimeoutError:
            pass  # Another process owns the queue; never launch a duplicate job.
