"""Real Git transaction/recovery tests; validation is injected, no paid calls."""
from __future__ import annotations
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from dataclasses import asdict, replace

from app.communication.checkpoint_quality_gate import GateEvidence
from app.communication.deferred_integration import change_fingerprint
from app.communication.human_adam_project_workspaces import ProjectWorkspaceRegistry
from app.communication.human_adam_workstream_catalog import WORKSTREAM_CATALOG
from app.communication.human_adam_turn_completion import TurnCompletionMetadata
from app.communication.luna_release import LunaReleaseStore
from app.communication.project_integration import ProjectIntegrationQueue, IntegrationError, _text
from tests.test_human_adam_project_workspaces import git

A='project-mmtx'
B='project-family-calendar'
META=TurnCompletionMetadata('Complete synthetic change','Projekt má požadovanou úpravu.','Přejmout výsledek.')


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup)
        self.root=Path(temp.name).resolve();self.source=self.root/'source';self.source.mkdir()
        git(self.source,'init','-b','main');git(self.source,'config','user.name','Synthetic')
        git(self.source,'config','user.email','synthetic@example.invalid')
        files={'.gitignore':'Samantha_Agent/data/private/\n__pycache__/\n',
               'Samantha_Agent/AGENTS.md':'Synthetic project\n',
               'Samantha_Agent/memory/MEMORY_INDEX.md':'Synthetic index\n',
               'Samantha_Agent/app.py':'original\n', 'Samantha_Agent/other.py':'other original\n'}
        rows=['| Oblast | Priorita | Rezim | Stav | Memory soubor | Handoff | Dalsi krok |',
              '| --- | --- | --- | --- | --- | --- | --- |']
        for record in WORKSTREAM_CATALOG:
            name=record.source_names[0] if record.source_names else record.name
            rows.append(f'| {name} | {record.priority} | {record.mode} | Původní | x | y | Pokračovat |')
        files['Samantha_Agent/memory/ACTIVE_PROJECTS.md']='\n'.join(rows)+'\n'
        from app.communication.human_adam_workstream_memory import WorkstreamMemoryRegistry
        for binding in WorkstreamMemoryRegistry().bindings():
            files['Samantha_Agent/'+binding.handoff_relative_path]='# Existing approved handoff\n'
            files['Samantha_Agent/'+binding.tvbcp_relative_path]='# Existing approved TVBCP\n'
        for name,text in files.items():
            path=self.source/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text)
        git(self.source,'add','--','.gitignore','Samantha_Agent');git(self.source,'commit','-m','Synthetic initial')
        self.registry=ProjectWorkspaceRegistry(source_repo=self.source,catalog=WORKSTREAM_CATALOG,
            worktrees=self.root/'worktrees',state_root=self.root/'state')
        self.release=LunaReleaseStore(self.root/'releases')
        self.gate=Mock(return_value=GateEvidence(True,0,3,0.1,'synthetic',mode='targeted',receipt_id='f'*64,policy_version='validation-v3'))
        self.queue=ProjectIntegrationQueue(self.registry,release_store=self.release,gate=self.gate)
        self.base=git(self.source,'rev-parse','HEAD')

    def owned(self, project=A, *, file='app.py', text='owned change\n', client='owned-request-0001'):
        self.registry.prepare(project);workspace=self.registry.manager(project)
        store=self.registry.wip_store(project)
        store.begin(workstream_id=project,client_message_id=client,workspace_status=workspace.status(),
                    integration_deferred=True,project_workspace=True)
        path=workspace.project_root/file;path.write_text(text)
        store.finalize(workstream_id=project,client_message_id=client,
                       workspace_status=workspace.status(),completion=META)
        return workspace,{'workstream_id':project,'client_message_id':client,
                         'operation_id':'d'*32,'thread_id':'synthetic-thread','continuation_kind':'completed_wip'}

    def enqueue(self, project=A, **kwargs):
        workspace,proof=self.owned(project,**kwargs)
        job=self.queue.enqueue(workstream_id=project,proof=proof,metadata=META)
        return workspace,proof,job

    def commit_source(self, path, text):
        target=self.source/'Samantha_Agent'/path;target.write_text(text)
        git(self.source,'add','--','Samantha_Agent/'+path);git(self.source,'commit','-m','Independent main change')
        return git(self.source,'rev-parse','HEAD')

    def test_inspection_never_creates_queue_worktrees_or_release_state(self):
        self.registry.prepare(A);workspace=self.registry.manager(A)
        before=git(self.source,'worktree','list','--porcelain')
        self.assertIsNone(self.queue.current(A,workspace.status()))
        self.assertEqual(self.queue.jobs(),[]);self.assertFalse(self.queue.worker_alive())
        self.assertFalse(self.queue.root.exists());self.assertFalse(self.release.root.exists())
        self.assertEqual(before,git(self.source,'worktree','list','--porcelain'))

    def test_success_preserves_working_bytes_advances_base_and_records_canonical_memory(self):
        workspace,proof,job=self.enqueue()
        before=(workspace.project_root/'app.py').read_bytes()
        advanced=self.commit_source('other.py','independent source content\n')
        result=self.queue.process(job['id'])
        self.assertEqual(result['state'],'completed',result)
        self.assertEqual((workspace.project_root/'app.py').read_bytes(),before)
        self.assertFalse(workspace.status()['dirty']);self.assertTrue(workspace.status()['ok'])
        self.assertEqual(workspace.status()['head'],result['snapshot'])
        self.assertEqual(workspace.status()['workspace_relation'],'source_ahead')
        self.assertFalse(self.registry.wip_store(A).path.exists())
        self.assertEqual((self.source/'Samantha_Agent/app.py').read_bytes(),before)
        self.assertEqual((self.source/'Samantha_Agent/other.py').read_text(),'independent source content\n')
        self.assertEqual(git(self.source,'rev-parse','HEAD'),result['checkpoint_head'])
        self.assertEqual(git(self.source,'rev-parse','HEAD^1'),advanced)
        self.assertEqual(git(self.source,'rev-parse','HEAD^2'),result['snapshot'])
        for relative in ('memory/handoffs/workstreams/'+A+'.md','memory/tvbcp/workstreams/'+A+'.md'):
            self.assertIn(META.summary,(self.source/'Samantha_Agent'/relative).read_text())
        self.assertIn(META.summary,(self.source/'Samantha_Agent/memory/ACTIVE_PROJECTS.md').read_text())
        self.assertEqual(self.queue.current(A,workspace.status())['state'],'completed')
        self.assertEqual(self.gate.call_count,1)
        self.assertEqual(self.gate.call_args.kwargs['validation_base'],advanced)

    def test_next_owned_change_can_undo_previous_integrated_edit(self):
        workspace,proof,job=self.enqueue();self.assertEqual(self.queue.process(job['id'])['state'],'completed')
        workspace,proof=self.owned(text='original\n',client='second-request-0002')
        second=self.queue.enqueue(workstream_id=A,proof=proof,metadata=META)
        result=self.queue.process(second['id'])
        self.assertEqual(result['state'],'completed',result)
        self.assertEqual((self.source/'Samantha_Agent/app.py').read_text(),'original\n')
        self.assertFalse(workspace.status()['dirty'])

    def test_conflict_preserves_both_versions_and_does_not_block_other_project(self):
        workspace,_,job=self.enqueue()
        other,proof=self.owned(B,file='other.py',text='other project\n',client='other-request-0002')
        main=self.commit_source('app.py','conflicting main content\n')
        result=self.queue.process(job['id'])
        self.assertEqual(result['state'],'conflict',result)
        self.assertGreater(result['conflict_count'],0);self.assertEqual(git(self.source,'rev-parse','HEAD'),main)
        self.assertEqual((workspace.project_root/'app.py').read_text(),'owned change\n')
        self.assertTrue(self.registry.wip_store(A).path.exists())
        second=self.queue.enqueue(workstream_id=B,proof=proof,metadata=META)
        self.assertEqual(self.queue.process(second['id'])['state'],'completed')
        self.assertEqual((self.source/'Samantha_Agent/app.py').read_text(),'conflicting main content\n')
        self.assertEqual((workspace.project_root/'app.py').read_text(),'owned change\n')

    def test_source_wip_waits_and_explicit_same_job_can_resume(self):
        workspace,proof,job=self.enqueue();path=self.source/'Samantha_Agent/other.py';path.write_text('source WIP\n')
        result=self.queue.process(job['id']);self.assertEqual(result['state'],'waiting_main')
        self.assertEqual(path.read_text(),'source WIP\n');self.assertEqual(self.gate.call_count,0)
        self.commit_source('other.py','source WIP\n')
        same=self.queue.enqueue(workstream_id=A,proof=proof,metadata=META)
        self.assertEqual(same['id'],job['id']);self.assertEqual(self.queue.process(job['id'])['state'],'completed')

    def freeze_release(self, state='queued'):
        self.release.root.mkdir(exist_ok=True);(self.release.root/('a'*32+'.json')).write_text('{}')
        self.release.load=Mock(return_value={'state':state})

    def test_release_freeze_defers_before_any_candidate_or_snapshot(self):
        workspace,_,job=self.enqueue();self.freeze_release()
        result=self.queue.process(job['id']);self.assertEqual(result['state'],'waiting_release')
        self.assertNotIn('snapshot',result);self.assertEqual(git(self.source,'rev-parse','HEAD'),self.base)
        self.release.load.return_value={'state':'completed'}
        self.assertEqual(self.queue.process(job['id'])['state'],'completed')

    def historical_release_pair(self):
        newer = self.commit_source('other.py', 'confirmed later release\n')
        old = {'state':'attention', 'phase':'done', 'push_state':'uncertain',
               'deployment_state':'not_started', 'target_head':self.base,
               'deployment_target':'cockpit', 'updated_at':'2026-11-30T09:00:00+00:00'}
        completed = {'state':'completed', 'phase':'done', 'pushed':True, 'deployed':True,
                     'push_state':'confirmed', 'deployment_state':'confirmed',
                     'target_head':newer, 'deployment_target':'cockpit',
                     'created_at':'2026-11-30T10:00:00+00:00',
                     'verification':{'state':'deployed', 'main_head':newer}}
        self.release.root.mkdir(exist_ok=True)
        rows = {'a'*32:old, 'b'*32:completed}
        for identity in rows:
            (self.release.root/(identity+'.json')).write_text('{}')
        self.release.load=Mock(side_effect=rows.__getitem__)
        return old, completed

    def test_confirmed_descendant_supersedes_historical_uncertainty_without_rewriting_receipts(self):
        self.historical_release_pair()
        before = {p.name:p.read_bytes() for p in self.release.root.glob('*.json')}
        self.assertFalse(self.queue._release_frozen())
        self.assertEqual(before, {p.name:p.read_bytes() for p in self.release.root.glob('*.json')})

    def test_historical_deployment_uncertainty_needs_confirmed_same_target_descendant(self):
        old, completed = self.historical_release_pair()
        old.update(push_state='confirmed', deployment_state='uncertain')
        self.assertFalse(self.queue._release_frozen())
        completed['deployment_target']='github_pages'
        self.assertTrue(self.queue._release_frozen())

    def test_active_or_requested_release_still_freezes_with_later_receipt(self):
        old, _ = self.historical_release_pair()
        old['state']='running'
        self.assertTrue(self.queue._release_frozen())
        old.update(state='attention', push_state='requested')
        self.assertTrue(self.queue._release_frozen())

    def test_signed_late_pages_proof_only_unfreezes_its_existing_main_ancestor(self):
        old, completed = self.historical_release_pair()
        completed['deployed']=False
        old.update(deployment_target='github_pages',push_state='already_aligned',deployment_state='uncertain')
        self.assertTrue(self.queue._release_frozen())
        before={p.name:(p.read_bytes(),p.stat().st_mtime_ns) for p in self.release.root.glob('*.json')}
        with patch.object(self.release,'pages_verification',return_value={'state':'deployed'}), \
             patch.object(self.release,'status',side_effect=AssertionError('GET must not repair')):
            self.assertFalse(self.queue._release_frozen())
            old['state']='running';self.assertTrue(self.queue._release_frozen())
            old.update(state='attention',deployment_state='requested');self.assertTrue(self.queue._release_frozen())
            old['deployment_state']='uncertain'
            old['target_head']=git(self.source,'commit-tree',self.base+'^{tree}','-p',self.base,'-m','Unpublished sibling')
            self.assertTrue(self.queue._release_frozen())
        self.assertEqual(before,{p.name:(p.read_bytes(),p.stat().st_mtime_ns) for p in self.release.root.glob('*.json')})

    def test_missing_older_or_unverified_successor_does_not_clear_uncertainty(self):
        _, completed = self.historical_release_pair()
        original = dict(completed)
        for change in ({'created_at':'2026-11-30T08:00:00+00:00'}, {'deployed':False},
                       {'verification':{'state':'deployed', 'main_head':self.base}},
                       {'created_at':'malformed'}, {'created_at':'2026-11-30T10:00:00'},
                       {'deployment_state':'uncertain'}):
            completed.clear(); completed.update(original); completed.update(change)
            self.assertTrue(self.queue._release_frozen(), change)

    def test_unrelated_git_history_does_not_supersede_uncertainty(self):
        old, _ = self.historical_release_pair()
        sibling = git(self.source, 'commit-tree', self.base+'^{tree}', '-p', self.base,
                      '-m', 'Separate unpublished candidate')
        old['target_head']=sibling
        self.assertTrue(self.queue._release_frozen())

    def test_confirmed_receipt_outside_current_main_does_not_supersede_uncertainty(self):
        _, completed = self.historical_release_pair()
        sibling = git(self.source, 'commit-tree', self.base+'^{tree}', '-p', self.base,
                      '-m', 'Separate published history')
        completed['target_head']=sibling
        completed['verification']={'state':'deployed', 'main_head':sibling}
        self.assertTrue(self.queue._release_frozen())

    def test_release_start_during_validation_keeps_frozen_main(self):
        workspace,_,job=self.enqueue();gate=self.gate.return_value
        self.gate.side_effect=lambda **kw:(self.freeze_release(),gate)[1]
        result=self.queue.process(job['id'])
        self.assertEqual(result['state'],'attention');self.assertEqual(result['reason'],'release_started_during_validation')
        self.assertEqual(git(self.source,'rev-parse','HEAD'),self.base);self.assertTrue(workspace.status()['dirty'])

    def test_main_advance_during_validation_is_never_overwritten(self):
        workspace,_,job=self.enqueue();gate=self.gate.return_value
        self.gate.side_effect=lambda **kw:(self.commit_source('other.py','race winner\n'),gate)[1]
        result=self.queue.process(job['id']);self.assertEqual(result['state'],'attention')
        self.assertEqual(result['reason'],'main_changed_during_validation')
        self.assertEqual((self.source/'Samantha_Agent/other.py').read_text(),'race winner\n')
        self.assertEqual((self.source/'Samantha_Agent/app.py').read_text(),'original\n')
        self.assertTrue(workspace.status()['dirty'])

    def test_new_owner_bytes_invalidate_queued_job(self):
        workspace,_,job=self.enqueue();(workspace.project_root/'app.py').write_text('new unconfirmed edit\n')
        self.assertEqual(self.queue.process(job['id'])['state'],'stale')
        self.assertEqual(self.gate.call_count,0);self.assertEqual(git(self.source,'rev-parse','HEAD'),self.base)

    def test_owner_changes_during_validation_are_preserved_without_main_apply(self):
        workspace,_,job=self.enqueue();gate=self.gate.return_value
        self.gate.side_effect=lambda **kw:((workspace.project_root/'app.py').write_text('external owner edit\n'),gate)[1]
        self.assertEqual(self.queue.process(job['id'])['state'],'failed')
        self.assertEqual(git(self.source,'rev-parse','HEAD'),self.base)
        self.assertEqual((workspace.project_root/'app.py').read_text(),'external owner edit\n')

    def test_failed_validation_keeps_source_and_owner_unchanged(self):
        workspace,_,job=self.enqueue();self.gate.return_value=GateEvidence(False,1,2,0.1,'failed')
        result=self.queue.process(job['id']);self.assertEqual(result['state'],'failed')
        self.assertTrue(workspace.status()['dirty']);self.assertEqual(git(self.source,'rev-parse','HEAD'),self.base)

    def test_candidate_mutation_after_gate_prevents_unvalidated_commit(self):
        workspace,_,job=self.enqueue();gate=self.gate.return_value
        def mutate(**kw):
            (kw['workspace'].project_root/'app.py').write_text('not tested')
            return gate
        self.gate.side_effect=mutate
        self.assertEqual(self.queue.process(job['id'])['state'],'failed')
        self.assertEqual(git(self.source,'rev-parse','HEAD'),self.base)

    def test_lost_ack_after_main_apply_recovers_without_second_main_commit(self):
        workspace,_,job=self.enqueue()
        with patch.object(self.queue,'_finalize_owner',side_effect=SystemExit('synthetic crash after FF')):
            with self.assertRaises(SystemExit):self.queue.process(job['id'])
        applied=git(self.source,'rev-parse','HEAD');self.assertNotEqual(applied,self.base)
        self.assertEqual(self.queue.load(job['id'])['state'],'applying')
        fresh=ProjectIntegrationQueue(self.registry,release_store=self.release,gate=self.gate)
        self.assertEqual(fresh.current(A,workspace.status())['state'],'attention')
        before={p.name:p.read_bytes() for p in fresh.root.glob('*.json')}
        fresh.current(A,workspace.status());self.assertEqual(before,{p.name:p.read_bytes() for p in fresh.root.glob('*.json')})
        self.assertEqual(fresh.process(job['id'])['state'],'completed')
        self.assertEqual(git(self.source,'rev-parse','HEAD'),applied);self.assertEqual(self.gate.call_count,1)
        self.assertFalse(workspace.status()['dirty'])

    def test_partial_owner_ref_advance_recovers_exact_files_without_reset(self):
        workspace,_,job=self.enqueue()
        from app.communication import project_integration as module
        real=module._text
        def crash(root,*args,**kw):
            saved=self.queue.load(job['id'])
            if Path(root)==workspace.workspace_root and args==('read-tree',saved.get('snapshot')):
                raise SystemExit('synthetic owner-index ACK crash')
            return real(root,*args,**kw)
        with patch.object(module,'_text',side_effect=crash):
            with self.assertRaises(SystemExit):self.queue.process(job['id'])
        self.assertEqual((workspace.project_root/'app.py').read_text(),'owned change\n')
        self.assertFalse(workspace.status()['ok'])
        result=self.queue.process(job['id']);self.assertEqual(result['state'],'completed',result)
        self.assertTrue(workspace.status()['ok']);self.assertFalse(workspace.status()['dirty'])

    def test_duplicate_completed_job_never_revalidates_or_reapplies(self):
        workspace,_,job=self.enqueue();first=self.queue.process(job['id'])
        self.assertEqual(first['state'],'completed')
        before=git(self.source,'rev-list','--count','HEAD');again=self.queue.process(job['id'])
        self.assertEqual(first['checkpoint_head'],again['checkpoint_head'])
        self.assertEqual(before,git(self.source,'rev-list','--count','HEAD'));self.assertEqual(self.gate.call_count,1)

    def test_blocked_private_file_and_symlink_never_enter_snapshot(self):
        workspace,proof=self.owned()
        (workspace.project_root/'.env').write_text('SYNTHETIC_DO_NOT_COMMIT=example\n')
        store=self.registry.wip_store(A)
        store._write(replace(store.load(),state='in_progress',change_count=0,change_fingerprint='',completion=None))
        self.registry.wip_store(A).finalize(workstream_id=A,client_message_id=proof['client_message_id'],
            workspace_status=workspace.status(),completion=META)
        with self.assertRaises(Exception):self.queue.enqueue(workstream_id=A,proof=proof,metadata=META)
        self.assertEqual(self.queue.jobs(),[])

    def test_original_index_is_not_staged_by_snapshot_or_conflict(self):
        workspace,_,job=self.enqueue();before=git(workspace.workspace_root,'diff','--cached','--name-only')
        self.commit_source('app.py','conflict\n');self.assertEqual(self.queue.process(job['id'])['state'],'conflict')
        self.assertEqual(before,git(workspace.workspace_root,'diff','--cached','--name-only'))

    def manager_with_owned_terminal_work(self, *, missing_metadata=False):
        from tests import test_human_adam_profiles as fixtures
        from app.communication.human_adam_work import WorkStore, normalized_request
        from app.communication.human_adam_completion_status import INTEGRATION_DEFERRED
        human='layer-human-adam-development'
        root=self.root/'profiles';root.mkdir()
        manager,*_=fixtures.HumanAdamProfileManagerTests().make_manager(root)
        self.addCleanup(manager.close);manager.project_workspaces=self.registry
        for role,identity in [('human_adam',human),('knihovna','project-knowledge-library')]:
            manager.profiles[role]['service'].workspace=self.registry.manager(identity)
        manager.connect()
        workspace,proof=self.owned(human)
        hub=manager.active_service.hub
        entry={'client_message_id':proof['client_message_id'],'thread_id':hub.thread_id,
               'turn_id':'synthetic-turn','status':'completed','delivery_confirmed':True,'recovery_required':False}
        hub.messages.append(entry)
        store=WorkStore(manager.state_path.parent/'owned_work')
        scope={'workstream_id':human,'profile_id':'human_adam','thread_id':hub.thread_id,'connection_generation':1}
        record,_=store.admit(normalized_request({'text':'Synthetic code change','client_message_id':proof['client_message_id'],
                                               'write_intent':True}),scope,'synthetic-owner',session_path=manager.active_service.state_path)
        store.change(record['operation_id'],'synthetic-owner','finished',fields={
            'lifecycle_state':'completed','delivery_state':'confirmed','turn_id':entry['turn_id']})
        if missing_metadata:
            markers=self.registry.wip_store(human)
            markers._write(replace(markers.load(),state='owned_wip_missing_metadata',completion=None))
        manager.completion_status_store.begin(workstream_id=human,client_message_id=proof['client_message_id'],base_head=self.base)
        manager.completion_status_store.update(workstream_id=human,client_message_id=proof['client_message_id'],state=INTEGRATION_DEFERRED)
        self.queue.completion_callback=manager._project_integration_completed
        manager._project_integration_queue=self.queue
        return manager,workspace

    def test_confirmed_manager_request_is_scoped_and_ack_is_idempotent_after_completion(self):
        from app.communication.deferred_integration import DEFERRED_INTEGRATION_CONFIRMATION
        manager,workspace=self.manager_with_owned_terminal_work()
        audit=manager.pending_integration_status();self.assertTrue(audit['can_integrate'],audit)
        scope=audit['integration_scope']
        with patch.object(self.queue,'start') as start:
            accepted=manager.integrate_deferred_changes(confirmation=DEFERRED_INTEGRATION_CONFIRMATION,expected_scope=scope)
            self.assertTrue(accepted['queued']);start.assert_called_once()
        identity=accepted['integration_job_id'];self.assertEqual(self.queue.process(identity)['state'],'completed')
        head=git(self.source,'rev-parse','HEAD')
        with patch.object(self.queue,'start') as start:
            duplicate=manager.integrate_deferred_changes(confirmation=DEFERRED_INTEGRATION_CONFIRMATION,expected_scope=scope)
            self.assertTrue(duplicate['duplicate_prevented']);self.assertFalse(duplicate['queued']);start.assert_not_called()
        self.assertEqual(git(self.source,'rev-parse','HEAD'),head)
        status=manager.completion_status_store.load(workstream_id=scope['workstream_id'])
        self.assertEqual(status.state,'checkpoint_completed');self.assertEqual(status.checkpoint_head,head)
        self.assertFalse(manager.pending_integration_status()['pending'])

    def test_wrong_project_or_stale_revision_is_rejected_before_enqueue(self):
        from app.communication.deferred_integration import DEFERRED_INTEGRATION_CONFIRMATION
        from app.codex_appserver import AppServerError
        manager,workspace=self.manager_with_owned_terminal_work();scope=manager.pending_integration_status()['integration_scope']
        for incorrect in (None,{**scope,'workstream_id':B},{**scope,'revision':'a'*64}):
            with self.assertRaises(AppServerError):
                manager.integrate_deferred_changes(confirmation=DEFERRED_INTEGRATION_CONFIRMATION,expected_scope=incorrect)
        self.assertEqual(self.queue.jobs(),[])

    def test_missing_metadata_uses_existing_explicit_recovery_then_same_queue(self):
        from app.communication.deferred_integration import OWNED_WIP_RECOVERY_CONFIRMATION
        manager,workspace=self.manager_with_owned_terminal_work(missing_metadata=True)
        audit=manager.pending_integration_status();self.assertTrue(audit['can_recover'],audit)
        with patch.object(self.queue,'start'):
            accepted=manager.recover_owned_changes(confirmation=OWNED_WIP_RECOVERY_CONFIRMATION,
                expected_scope=audit['integration_scope'],commit_message=META.commit_message,
                summary=META.summary,next_step=META.next_step)
        self.assertEqual(self.queue.process(accepted['integration_job_id'])['state'],'completed')
        self.assertFalse(workspace.status()['dirty'])

    def test_worker_keeps_original_scope_after_ui_switch_and_does_not_use_profile_operation(self):
        from app.communication.deferred_integration import DEFERRED_INTEGRATION_CONFIRMATION
        manager,workspace=self.manager_with_owned_terminal_work();scope=manager.pending_integration_status()['integration_scope']
        with patch.object(self.queue,'start'):
            accepted=manager.integrate_deferred_changes(confirmation=DEFERRED_INTEGRATION_CONFIRMATION,expected_scope=scope)
        manager.activate_grouped_workstream(workstream_id='project-knowledge-library',confirmed=True)
        selected=manager.active_workstream_id
        with manager.profile_operation():
            result=self.queue.process(accepted['integration_job_id'])
        self.assertEqual(result['state'],'completed');self.assertEqual(manager.active_workstream_id,selected)
        self.assertFalse(workspace.status()['dirty'])
        self.assertIsNone(manager.completion_status_store.load(workstream_id=selected))

    def test_publication_audits_only_exact_main_and_preserves_parked_project(self):
        from app.communication.main_publication_workspace import MainPublicationWorkspace
        from app.communication.simple_main_deploy import audit_simple_main_deployment as audit_clean_main_deployment
        workspace,_,job=self.enqueue();before=(workspace.project_root/'app.py').read_bytes()
        git(self.source,'update-ref','refs/remotes/origin/main',self.base)
        source=MainPublicationWorkspace(self.source)
        result=audit_clean_main_deployment(workspace=source,workstream_id=A,allow_origin_behind=True,
                                           code_stamp_factory=lambda w:'a'*16)
        self.assertTrue(result['ready']);self.assertTrue(result['workspaces'][0]['project_copies_independent'])
        self.assertEqual((workspace.project_root/'app.py').read_bytes(),before);self.assertTrue(workspace.status()['dirty'])
        (self.source/'Samantha_Agent/app.py').write_text('main WIP')
        with self.assertRaises(Exception):
            audit_clean_main_deployment(workspace=source,workstream_id=A,allow_origin_behind=True,
                                        code_stamp_factory=lambda w:'a'*16)

    def test_main_publication_view_cannot_checkpoint_or_sync(self):
        from app.communication.main_publication_workspace import MainPublicationWorkspace
        source=MainPublicationWorkspace(self.source)
        for call in (source.checkpoint,source.sync_from_main):
            with self.assertRaises(Exception):call(confirmed=True)
        self.assertEqual(git(self.source,'rev-parse','HEAD'),self.base)

    def test_private_scope_does_not_enable_publication_of_unintegrated_active_work(self):
        manager,workspace=self.manager_with_owned_terminal_work()
        with self.assertRaises(Exception):manager._main_remote_sync_workspaces()
        self.assertEqual(manager._publication_workspace(manager.active_service).workspace_root,self.source)

    def test_binary_untracked_file_is_captured_and_preserved_byte_for_byte(self):
        workspace,proof=self.owned(file='picture.bin',text='initial binary fixture')
        path=workspace.project_root/'picture.bin';payload=bytes(range(256))*20;path.write_bytes(payload)
        markers=self.registry.wip_store(A)
        markers._write(replace(markers.load(),state='in_progress',change_count=0,change_fingerprint='',completion=None))
        markers.finalize(workstream_id=A,client_message_id=proof['client_message_id'],workspace_status=workspace.status(),completion=META)
        job=self.queue.enqueue(workstream_id=A,proof=proof,metadata=META)
        self.assertEqual(self.queue.process(job['id'])['state'],'completed')
        self.assertEqual(path.read_bytes(),payload)
        self.assertEqual((self.source/'Samantha_Agent/picture.bin').read_bytes(),payload)

    def test_one_queue_worker_lease_prevents_duplicate_execution(self):
        from app.file_persistence import exclusive_file_lock,FileLockTimeoutError
        workspace,_,job=self.enqueue()
        with exclusive_file_lock(self.queue.root/'worker'):
            with self.assertRaises(FileLockTimeoutError):self.queue.process(job['id'])
            self.assertTrue(self.queue.worker_alive())
        self.assertEqual(self.gate.call_count,0)
        self.assertEqual(self.queue.process(job['id'])['state'],'completed')

    def test_unattested_validation_result_cannot_advance_main(self):
        workspace,_,job=self.enqueue()
        self.gate.return_value=GateEvidence(True,0,3,.1,'no signed receipt')
        self.assertEqual(self.queue.process(job['id'])['state'],'failed')
        self.assertEqual(git(self.source,'rev-parse','HEAD'),self.base)

    def test_lost_ack_after_owner_cleanup_is_visible_and_recoverable(self):
        workspace,_,job=self.enqueue()
        with patch.object(self.queue,'_completed',side_effect=SystemExit('synthetic final ACK loss')):
            with self.assertRaises(SystemExit):self.queue.process(job['id'])
        self.assertFalse(workspace.status()['dirty'])
        self.assertEqual(self.queue.current(A,workspace.status())['state'],'attention')
        head=git(self.source,'rev-parse','HEAD')
        self.assertEqual(self.queue.process(job['id'])['state'],'completed')
        self.assertEqual(head,git(self.source,'rev-parse','HEAD'));self.assertEqual(self.gate.call_count,1)

    def test_confirmed_new_candidate_preserves_old_receipt_after_known_main_drift(self):
        workspace,proof,job=self.enqueue();gate=self.gate.return_value
        self.gate.side_effect=lambda **kw:(self.commit_source('other.py','new winner\n'),gate)[1]
        first=self.queue.process(job['id']);self.assertEqual(first['state'],'attention')
        self.gate.side_effect=None
        new=self.queue.enqueue(workstream_id=A,proof=proof,metadata=META,retry_of=job['id'])
        self.assertNotEqual(new['id'],job['id'])
        result=self.queue.process(new['id']);self.assertEqual(result['state'],'completed',result)
        self.assertEqual(self.queue.load(job['id'])['state'],'attention')
        self.assertEqual((self.source/'Samantha_Agent/other.py').read_text(),'new winner\n')
        self.assertEqual(self.queue.load(new['id'])['retry_of'],job['id'])

    def test_candidate_validation_uses_fresh_registered_policy_without_caller_test_selection(self):
        import subprocess
        from app.communication.project_integration import run_candidate_validation
        workspace=self.registry.manager(A)
        value=self.gate.return_value.public_dict()
        with patch('app.communication.project_integration.subprocess.run',return_value=
                   subprocess.CompletedProcess([],0,json.dumps(value),'')) as run:
            result=run_candidate_validation(workspace=workspace,validation_base=self.base,log_path=self.root/'private.log')
        self.assertTrue(result.passed)
        command=run.call_args.args[0]
        self.assertIn('run_checkpoint_quality_gate',command[2])
        self.assertEqual(command[3],str(workspace.project_root));self.assertEqual(command[6],self.base)
        self.assertEqual(run.call_args.kwargs['cwd'],workspace.project_root)
        self.assertFalse(any('--full' in arg or '--skip' in arg or '--test-modules' in arg for arg in command))

    def test_actual_ui_post_pins_scope_and_never_replays_after_unknown_response(self):
        import subprocess
        from app.communication.human_adam_ui import HUMAN_ADAM_HTML
        from scripts.cockpit_quality_gate import node_binary
        start=HUMAN_ADAM_HTML.index('async function integrateDeferredChanges()')
        end=HUMAN_ADAM_HTML.index('function syncIntegrationRecoveryAction()',start)
        function=HUMAN_ADAM_HTML[start:end]
        script=r'''
const assert=require('node:assert/strict');
const scope={workstream_id:'project-a',client_message_id:'original-request',operation_id:'x',revision:'r'};
let pendingIntegrationAudit, integrationBtn={disabled:false}, integrationConfirmation={value:'CONFIRM',disabled:false};
let integrationAuditMeta={textContent:''},notice={textContent:''},calls=[],fail=false;
function prepare(){pendingIntegrationAudit={confirmation_text:'CONFIRM',integration_scope:{...scope}};integrationBtn.disabled=false;}
async function api(path,options={}){calls.push({path,...options});
 if(options.method==='POST'){assert.deepEqual(JSON.parse(options.body).scope,scope);if(fail)throw Error('lost response');return {ok:true,queued:true};}
 return {ok:true};}
async function loadWork(){pendingIntegrationAudit=null;return api('/api/human-adam/workspace');}
''' +function+r'''
(async()=>{
 prepare();await integrateDeferredChanges();await integrateDeferredChanges();
 assert.equal(calls.filter(x=>x.method==='POST').length,1);
 assert(!notice.textContent.includes('je v main'));assert(!notice.textContent.includes('pushnut'));
 assert(notice.textContent.includes('fronty'));
 calls=[];prepare();fail=true;await integrateDeferredChanges();
 assert.equal(calls.filter(x=>x.method==='POST').length,1);
 assert.equal(calls.filter(x=>x.path==='/api/human-adam/workspace').length,1);
 assert(integrationAuditMeta.textContent.includes('nelze potvrdit'));
})().catch(error=>{console.error(error);process.exitCode=1;});
'''
        result=subprocess.run([node_binary(),'-e',script],capture_output=True,text=True,timeout=15)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)

    def test_actual_queue_poll_only_reads_and_discards_changed_project(self):
        import subprocess
        from app.communication.human_adam_ui import HUMAN_ADAM_HTML
        from scripts.cockpit_quality_gate import node_binary
        start=HUMAN_ADAM_HTML.index('function scheduleIntegrationQueueRead(audit)')
        end=HUMAN_ADAM_HTML.index('function renderPendingIntegrationAudit(audit)',start)
        function=HUMAN_ADAM_HTML[start:end]
        script=r'''
const assert=require('node:assert/strict');
let timers=[],integrationQueueTimer=null,workPanel={hidden:false},activeWorkstreamId='a',reads=[],renders=0;
let integrationAuditMeta={textContent:''},pause=false,release;
const window={clearTimeout(){},setTimeout(callback){timers.push(callback);return timers.length;}};
async function api(path,options){reads.push({path,options});if(pause)await new Promise(r=>release=r);return {ok:true};}
function renderWork(){renders++;}
function syncControls(){}
''' +function+r'''
(async()=>{
 const audit={integration_queue:{active:true}};
 scheduleIntegrationQueueRead(audit);await timers.pop()();
 assert.equal(renders,1);assert.deepEqual(reads,[{path:'/api/human-adam/workspace',options:undefined}]);
 scheduleIntegrationQueueRead(audit);activeWorkstreamId='b';await timers.pop()();assert.equal(reads.length,1);
 activeWorkstreamId='a';scheduleIntegrationQueueRead(audit);pause=true;const reading=timers.pop()();
 await Promise.resolve();activeWorkstreamId='b';release();await reading;assert.equal(renders,1);
 assert(reads.every(row=>row.options===undefined));
})().catch(error=>{console.error(error);process.exitCode=1;});
'''
        result=subprocess.run([node_binary(),'-e',script],capture_output=True,text=True,timeout=15)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
