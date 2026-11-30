"""Real Git ownership/isolation plus synthetic protocol integration (no model)."""
from __future__ import annotations

import json
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from app.codex_appserver import AppServerError
from app.communication.deferred_integration import DeferredIntegrationError
from app.communication.human_adam_project_workspaces import ProjectWorkspaceRegistry, content_changes
from app.communication.human_adam_workstream_catalog import WORKSTREAM_CATALOG
from app.communication.human_adam_workstream_threads import WorkstreamThreadRegistry
from app.communication.session_hub import CanonicalSessionHub, SessionBusyError
from tests import test_human_adam_profiles as fixtures
from tests.test_communication_session_hub import FakeClient
from tests.test_human_adam_interrupt import InterruptClient

def wait_until(predicate, timeout=10):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(.01)
    raise AssertionError('Synthetic project integration did not reach the expected state')


HUMAN = 'layer-human-adam-development'
LIBRARY = 'project-knowledge-library'
A = 'project-mmtx'
B = 'project-family-calendar'


def git(root, *args):
    result = subprocess.run(['git', '-C', str(root), *args], capture_output=True, text=True, check=True)
    return result.stdout.strip()


class ProjectWorkspaceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.source = self.root/'source'; self.source.mkdir()
        git(self.source, 'init', '-b', 'main')
        git(self.source, 'config', 'user.name', 'Synthetic')
        git(self.source, 'config', 'user.email', 'synthetic@example.invalid')
        for relative in ('Samantha_Agent/AGENTS.md', 'Samantha_Agent/memory/MEMORY_INDEX.md', 'Samantha_Agent/app.py'):
            path = self.source/relative; path.parent.mkdir(parents=True, exist_ok=True); path.write_text('original\n')
        git(self.source, 'add', 'Samantha_Agent')
        git(self.source, 'commit', '-m', 'Synthetic base')
        git(self.source, 'remote', 'add', 'origin', 'https://example.invalid/never-contacted.git')
        self.registry = self.new_registry()

    def new_registry(self, **kwargs):
        return ProjectWorkspaceRegistry(source_repo=self.source, catalog=WORKSTREAM_CATALOG,
            worktrees=self.root/'worktrees', state_root=self.root/'state', **kwargs)

    def edit(self, project, text='owned change\n'):
        path = self.registry.manager(project).project_root/'app.py'; path.write_text(text)
        return path

    def advance_source(self):
        path = self.source/'Samantha_Agent/other.py'; path.write_text('foreign commit\n')
        git(self.source, 'add', 'Samantha_Agent/other.py'); git(self.source, 'commit', '-m', 'Independent source advance')
        path.write_text('foreign WIP\n')

    def test_inspection_is_inert_and_catalog_paths_are_validated(self):
        self.registry.manager(A).status()
        self.assertFalse((self.root/'state').exists()); self.assertFalse((self.root/'worktrees').exists())
        for identity in ('../bad', 'missing-project'):
            with self.assertRaises(AppServerError): self.registry.prepare(identity)
        archived = [r.workstream_id for r in WORKSTREAM_CATALOG if r.mode == 'archived']
        for identity in archived:
            with self.assertRaises(AppServerError): self.registry.prepare(identity)

    def test_own_worktrees_share_objects_and_never_copy_source_wip(self):
        (self.source/'Samantha_Agent/app.py').write_text('foreign source WIP\n')
        self.registry.prepare(A); self.registry.prepare(B)
        a, b = self.registry.manager(A), self.registry.manager(B)
        self.assertNotEqual(a.workspace_root, b.workspace_root)
        self.assertEqual((a.project_root/'app.py').read_text(), 'original\n')
        self.assertEqual(git(a.workspace_root, 'rev-parse', '--git-common-dir'), git(b.workspace_root, 'rev-parse', '--git-common-dir'))
        self.edit(A); self.assertFalse(b.status()['dirty'])
        self.assertTrue(a.status()['ok']); self.assertEqual(a.status()['shared_git_remote_count'], 1)
        self.assertEqual((self.source/'Samantha_Agent/app.py').read_text(), 'foreign source WIP\n')

    def test_source_advance_and_foreign_dirty_copy_do_not_move_own_base(self):
        initial = self.registry.prepare(A)['head']; self.edit(A)
        self.advance_source(); self.registry.prepare(B); self.edit(B, 'second project\n')
        status = self.registry.prepare(A)
        self.assertEqual(status['head'], initial); self.assertEqual(status['workspace_relation'], 'source_ahead')
        self.assertTrue(status['dirty']); self.assertTrue(status['ok'])
        self.assertEqual((self.registry.manager(A).project_root/'app.py').read_text(), 'owned change\n')

    def test_leases_are_per_project_and_shared_across_registry_instances(self):
        self.registry.prepare(A); self.registry.prepare(B)
        second = self.new_registry()
        with self.registry.write_lease(A):
            with second.write_lease(B): pass
            with self.assertRaises(SessionBusyError):
                with second.write_lease(A): pass

    def test_non_main_source_cannot_materialize_copies(self):
        git(self.source, 'checkout', '-b', 'foreign-development')
        with self.assertRaises(AppServerError): self.registry.prepare(A)
        self.assertFalse((self.root/'state').exists()); self.assertFalse((self.root/'worktrees').exists())

    def test_preexisting_path_and_branch_are_preserved(self):
        root = self.registry.manager(A).workspace_root; root.mkdir(parents=True)
        (root/'keep.txt').write_text('preserve')
        with self.assertRaises(AppServerError): self.registry.prepare(A)
        self.assertEqual((root/'keep.txt').read_text(), 'preserve')
        git(self.source, 'branch', 'human-adam/'+B)
        with self.assertRaises(AppServerError): self.registry.prepare(B)
        self.assertEqual(git(self.source, 'rev-parse', 'human-adam/'+B), git(self.source, 'rev-parse', 'HEAD'))

    def test_corrupt_metadata_and_changed_branch_are_rejected(self):
        self.registry.prepare(A); manager = self.registry.manager(A)
        old = manager.metadata_path.read_text(); manager.metadata_path.write_text('{broken')
        with self.assertRaises(AppServerError): self.registry.prepare(A)
        manager.metadata_path.write_text(old)
        git(manager.workspace_root, 'checkout', '-b', 'foreign-owner')
        with self.assertRaises(AppServerError): self.registry.prepare(A)

    def test_symlink_roots_and_metadata_cannot_be_adopted(self):
        alias = self.root/'alias'; alias.symlink_to(self.source, target_is_directory=True)
        with self.assertRaises(AppServerError):
            ProjectWorkspaceRegistry(source_repo=self.source, catalog=WORKSTREAM_CATALOG, worktrees=alias)
        self.registry.prepare(A); manager = self.registry.manager(A)
        # Rename preserves the original proof; no deletion or replacement contents.
        original = manager.metadata_path.with_suffix('.preserved'); manager.metadata_path.rename(original)
        manager.metadata_path.symlink_to(original)
        with self.assertRaises(AppServerError): self.registry.prepare(A)

    def test_create_ack_recovery_does_not_create_another_copy(self):
        self.registry.prepare(A); manager = self.registry.manager(A)
        data = json.loads(manager.metadata_path.read_text()); data['state'] = 'creating'; manager.metadata_path.write_text(json.dumps(data))
        with patch('app.communication.human_adam_project_workspaces._run_git', wraps=__import__('app.communication.human_adam_project_workspaces', fromlist=['_run_git'])._run_git) as runner:
            self.assertTrue(self.new_registry().prepare(A)['project_binding_ready'])
        self.assertFalse(any('worktree' in call.args[1] and 'add' in call.args[1] for call in runner.call_args_list))

    def test_content_proof_rejects_same_path_edits_and_index_changes(self):
        self.registry.prepare(A); manager = self.registry.manager(A); store = self.registry.wip_store(A)
        store.begin(workstream_id=A, client_message_id='first-request-0001', workspace_status=manager.status(), integration_deferred=True, project_workspace=True)
        path = self.edit(A)
        store.finalize(workstream_id=A, client_message_id='first-request-0001', workspace_status=manager.status(), completion=None)
        self.advance_source()
        store.verify_owned(workstream_id=A, workspace_status=manager.status(), project_workspace=True, allow_source_ahead=True)
        path.write_text('OTHER change\n')
        with self.assertRaises(DeferredIntegrationError):
            store.verify_owned(workstream_id=A, workspace_status=manager.status(), project_workspace=True, allow_source_ahead=True)
        path.write_text('owned change\n'); before = content_changes(manager.workspace_root)
        git(manager.workspace_root, 'add', 'Samantha_Agent/app.py')
        self.assertNotEqual(before, content_changes(manager.workspace_root))

    def test_dirty_legacy_shared_owner_is_preserved_for_migration(self):
        from app.communication.human_adam_workspace import HumanAdamWorkspaceManager
        clone = self.root/'old-human'; git(self.source, 'clone', '--no-hardlinks', str(self.source), str(clone))
        git(clone, 'remote', 'remove', 'origin')
        legacy = HumanAdamWorkspaceManager(source_repo=self.source, workspace_root=clone, metadata_path=self.root/'legacy.json')
        (clone/'Samantha_Agent/app.py').write_text('pre-upgrade WIP\n')
        registry = self.new_registry(legacy={HUMAN:legacy}, legacy_active_id=A)
        status = registry.prepare(A)
        self.assertTrue(status['project_migration_required']); self.assertEqual(registry.manager(A).workspace_root, clone)
        self.assertNotEqual(registry.manager(HUMAN).workspace_root, clone)
        fresh = self.new_registry(legacy={HUMAN:legacy}, legacy_active_id=HUMAN)
        self.assertEqual(fresh.manager(A).workspace_root, clone)

    def legacy_registry(self):
        from app.communication.human_adam_workspace import HumanAdamWorkspaceManager
        clone = self.root/'old-human'
        git(self.source, 'clone', '--no-hardlinks', str(self.source), str(clone))
        git(clone, 'remote', 'remove', 'origin')
        legacy = HumanAdamWorkspaceManager(source_repo=self.source, workspace_root=clone, metadata_path=self.root/'legacy.json')
        registry = self.new_registry(legacy={HUMAN:legacy})
        registry.prepare(HUMAN)
        return registry, clone

    def test_terminal_legacy_ff_is_acknowledged_under_writer_without_moving_files(self):
        registry, clone = self.legacy_registry()
        manager = registry.manager(HUMAN); original_base = manager.status()['project_base_head']
        self.advance_source()
        git(clone, 'fetch', str(self.source), 'main'); git(clone, 'merge', '--ff-only', 'FETCH_HEAD')
        before = (clone/'Samantha_Agent/other.py').read_bytes()
        self.assertTrue(manager.status()['project_base_update_available'])
        self.assertEqual(manager._metadata()['base_head'], original_base, 'GET must not adopt a base')
        with registry.write_lease(HUMAN):
            self.assertEqual(manager.status()['head'], manager.status()['project_base_head'])
        self.assertEqual((clone/'Samantha_Agent/other.py').read_bytes(), before)
        self.assertTrue((self.source/'Samantha_Agent/other.py').read_text().endswith('WIP\n'))

    def test_legacy_rewind_divergence_dirty_and_ownership_cannot_be_adopted(self):
        for mode in ('rewind', 'diverged', 'dirty', 'ownership', 'migration'):
            with self.subTest(mode=mode):
                # Independent real repositories for each rejected state.
                fixture = ProjectWorkspaceTests('test_inspection_is_inert_and_catalog_paths_are_validated')
                fixture.setUp(); self.addCleanup(fixture.doCleanups)
                registry, clone = fixture.legacy_registry(); manager = registry.manager(HUMAN)
                old_meta = manager.metadata_path.read_bytes()
                fixture.advance_source()
                git(clone, 'fetch', str(fixture.source), 'main')
                if mode == 'rewind':
                    git(clone, 'merge', '--ff-only', 'FETCH_HEAD')
                    registry.prepare(HUMAN)
                    old_meta = manager.metadata_path.read_bytes()
                    git(clone, 'update-ref', 'refs/heads/main', git(clone, 'rev-parse', 'HEAD~1'))
                    # Preserve a clean worktree at the rewound ref in this fixture.
                    git(clone, 'read-tree', '-u', '--reset', 'HEAD')
                elif mode == 'diverged':
                    git(clone, 'config', 'user.name', 'Synthetic'); git(clone, 'config', 'user.email', 'synthetic@example.invalid')
                    (clone/'private.txt').write_text('foreign commit\n'); git(clone, 'add', 'private.txt'); git(clone, 'commit', '-m', 'Foreign')
                else:
                    git(clone, 'merge', '--ff-only', 'FETCH_HEAD')
                    if mode == 'dirty': (clone/'Samantha_Agent/app.py').write_text('preserved WIP\n')
                    elif mode == 'ownership': registry.wip_store(HUMAN).path.write_text('{}')
                    else:
                        metadata = manager._metadata(); metadata['migration_required'] = True
                        manager._write_metadata(metadata); old_meta = manager.metadata_path.read_bytes()
                with self.assertRaises(AppServerError):
                    with registry.write_lease(HUMAN): self.fail('unsafe writer admitted')
                self.assertEqual(manager.metadata_path.read_bytes(), old_meta)

    def test_async_write_after_terminal_legacy_ff_uses_updated_evidence_without_reconnect(self):
        registry, clone = self.legacy_registry(); self.registry = registry
        manager, client = self.make_live_manager()
        self.advance_source()
        git(clone, 'fetch', str(self.source), 'main'); git(clone, 'merge', '--ff-only', 'FETCH_HEAD')
        old_base = registry.manager(HUMAN).status()['project_base_head']
        self.assertNotEqual(old_base, git(clone, 'rev-parse', 'HEAD'))
        identity = self.start_turn(manager, 'legacy-ff-development-0001')
        self.assertEqual(registry.manager(HUMAN).status()['project_base_head'], git(clone, 'rev-parse', 'HEAD'))
        self.stop(manager, client, identity)
        self.assertEqual(client.count('turn/start'), 1)

    def make_manager(self):
        root = self.root/'profiles'; root.mkdir()
        manager, *_ = fixtures.HumanAdamProfileManagerTests().make_manager(root)
        manager.project_workspaces = self.registry
        for role, identity in [('human_adam', HUMAN), ('knihovna', LIBRARY)]:
            service = manager.profiles[role]['service']; service.workspace = self.registry.manager(identity)
        def factory(record, state_path):
            return CanonicalSessionHub(state_path=state_path, workspace=self.registry.manager(record.workstream_id).workspace_root,
                client_factory=FakeClient, developer_instructions='Synthetic project', sandbox='workspace-write',
                sandbox_policy={}, approval_policy='never', reasoning_effort='low')
        manager.workstream_threads = WorkstreamThreadRegistry(state_root=root/'threads', hub_factory=factory,
            workspace_status=lambda: (_ for _ in ()).throw(AssertionError('Foreign shared guard must not run')),
            reserved_workstream_ids={HUMAN, LIBRARY}, project_workspaces=self.registry)
        self.addCleanup(manager.close)
        return manager

    def test_switch_parks_wip_and_preserves_existing_thread_ids(self):
        manager = self.make_manager(); manager.connect()
        manager.activate_grouped_workstream(workstream_id=A, confirmed=True)
        first = manager.active_service.hub.snapshot()['thread_id']; self.edit(A)
        self.advance_source()
        manager.activate_grouped_workstream(workstream_id=B, confirmed=True)
        self.assertEqual(manager.active_service.workspace.workspace_root, self.registry.manager(B).workspace_root)
        manager.activate_grouped_workstream(workstream_id=A, confirmed=True)
        self.assertEqual(manager.active_service.hub.snapshot()['thread_id'], first)
        self.assertTrue(manager.active_service.workspace.status()['dirty'])
        self.assertTrue(manager.pending_integration_status()['pending'])
        self.assertFalse(manager.pending_integration_status()['can_integrate'])

    def test_failed_switch_restores_previous_project_and_wip(self):
        manager = self.make_manager(); manager.connect(); self.edit(HUMAN)
        previous = manager.active_service
        with patch.object(manager.workstream_threads, 'open', side_effect=AppServerError('Synthetic connect failure')):
            with self.assertRaises(AppServerError): manager.activate_grouped_workstream(workstream_id=A, confirmed=True)
        self.assertEqual(manager.active_workstream_id, HUMAN); self.assertIs(manager.active_service, previous)
        self.assertTrue(previous.hub.snapshot()['connected']); self.assertTrue(previous.workspace.status()['dirty'])

    def start_turn(self, manager, client_id, parent=''):
        payload = {'text':'Synthetic authorized development', 'client_message_id':client_id, 'write_intent':True}
        if parent: payload['continue_from_client_message_id'] = parent
        result = manager.submit_work(expected_workstream_id=manager.active_workstream_id, **payload)
        identity = result['operations'][0]['operation_id']
        wait_until(lambda: manager.work_controller.view(manager.active_workstream_id, identity=identity)['operations'][0]['capabilities']['interrupt']
                   or manager.work_controller._handles[identity].finished.is_set(), timeout=10)
        self.assertFalse(manager.work_controller._handles[identity].finished.is_set(),
                            manager.work_controller._handles[identity].response)
        return identity

    def make_live_manager(self):
        manager = self.make_manager(); client = InterruptClient(); self.addCleanup(client.close)
        service = manager.active_service
        service._hub = CanonicalSessionHub(state_path=service.state_path, workspace=service.workspace.workspace_root,
            client_factory=lambda: client, developer_instructions='Synthetic project permissions', sandbox='workspace-write',
            sandbox_policy={}, approval_policy='never', reasoning_effort='low')
        manager.connect()
        def close_workers():
            client.close()
            if manager._work_controller:
                for handle in manager._work_controller._handles.values():
                    if handle.thread: handle.thread.join(3)
        self.addCleanup(close_workers)
        return manager, client

    def wait_end(self, manager, identity):
        self.assertTrue(manager.work_controller._handles[identity].finished.wait(5))
        return manager.work_controller.store.load(identity)

    def stop(self, manager, client, identity):
        wait_until(lambda:manager.work_controller.view(HUMAN, identity=identity)['operations'][0]['capabilities']['interrupt'])
        manager.work_controller.interrupt(HUMAN, {'operation_id':identity, 'command_id':'ha07-'+identity, 'expectedTurnId':client.turn})
        self.assertEqual(self.wait_end(manager, identity)['lifecycle_state'], 'interrupted')

    def test_stop_reconnect_continue_after_foreign_advance_uses_exact_owned_wip(self):
        manager, client = self.make_live_manager(); parent_id = 'project-parent-request-0001'
        parent = self.start_turn(manager, parent_id); self.edit(HUMAN); self.stop(manager, client, parent)
        self.advance_source(); previous_starts = client.count('turn/start'); manager.active_service.hub.close()
        client = InterruptClient(); self.addCleanup(client.close)
        manager.active_service.hub.client_factory = lambda: client
        manager.connect()
        proof = manager._interrupted_work_continuation(manager.active_service)
        self.assertIsNotNone(proof); self.assertEqual(proof['continuation_kind'], 'interrupted')
        client.turn = 'synthetic-child-turn'; client.users = []
        child = self.start_turn(manager, 'project-child-request-0002', parent_id)
        wait_until(lambda:manager.work_controller.store.load(child).get('continuation_of') == parent, timeout=10)
        self.stop(manager, client, child)
        self.assertEqual(self.registry.wip_store(HUMAN).load().client_message_id, 'project-child-request-0002')
        self.assertEqual(previous_starts + client.count('turn/start'), 2)
        self.assertEqual(git(self.registry.manager(HUMAN).workspace_root, 'rev-parse', 'HEAD'), self.registry.manager(HUMAN).status()['project_base_head'])

    def test_content_tamper_and_unknown_delivery_deny_continuation(self):
        manager, client = self.make_live_manager(); parent = self.start_turn(manager, 'tamper-parent-request-0001')
        path = self.edit(HUMAN); self.stop(manager, client, parent)
        self.assertIsNotNone(manager._interrupted_work_continuation(manager.active_service))
        path.write_text('foreign edit\n')
        self.assertIsNone(manager._interrupted_work_continuation(manager.active_service))
        path.write_text('owned change\n')
        marker = manager.deferred_integration_store.path
        data = json.loads(marker.read_text()); data['state'] = 'delivery_unknown'; marker.write_text(json.dumps(data))
        self.assertIsNone(manager._interrupted_work_continuation(manager.active_service))

    def test_all_legacy_integration_entrypoints_reject_project_worktrees(self):
        manager = self.make_manager()
        calls = [lambda:manager.checkpoint(),
                 lambda:manager.simple_main_checkpoint(commit_message='x', summary='x', next_step='x', confirmed=True),
                 lambda:manager.simple_lazy_workstream_checkpoint(commit_message='x', summary='x', next_step='x', confirmed=True),
                 lambda:manager.integrate_deferred_changes(confirmation='anything'),
                 lambda:manager.recover_owned_changes(confirmation='anything', commit_message='x', summary='x', next_step='x')]
        for call in calls:
            with self.assertRaises(AppServerError): call()

    def test_completed_wip_continues_without_automatic_main_integration(self):
        manager, client = self.make_live_manager(); parent_client = 'completed-parent-request-0001'
        parent = self.start_turn(manager, parent_client); self.edit(HUMAN)
        client.finish(); self.assertEqual(self.wait_end(manager, parent)['lifecycle_state'], 'completed')
        result = manager.work_controller._handles[parent].response
        self.assertEqual(result['automatic_completion']['state'], 'deferred_project_workspace')
        proof = manager._interrupted_work_continuation(manager.active_service)
        self.assertEqual(proof['continuation_kind'], 'completed_wip')
        client.turn = 'completed-followup-turn'; client.users = []
        child = self.start_turn(manager, 'completed-child-request-0002', parent_client)
        self.stop(manager, client, child)
        self.assertEqual(manager.work_controller.store.load(child)['continuation_of'], parent)
        self.assertFalse(manager.pending_integration_status()['can_integrate'])

    def test_undispatched_continuation_preserves_previous_ownership(self):
        manager, client = self.make_live_manager(); parent_client = 'failed-parent-request-0001'
        parent = self.start_turn(manager, parent_client); self.edit(HUMAN); self.stop(manager, client, parent)
        before = manager.deferred_integration_store.path.read_bytes()
        with patch.object(manager.active_service, 'send', side_effect=AppServerError('Synthetic before dispatch')):
            result = manager.submit_work(text='Continue project', client_message_id='failed-child-request-0002',
                write_intent=True, continue_from_client_message_id=parent_client)
            child = result['operations'][0]['operation_id']
            self.assertEqual(self.wait_end(manager, child)['lifecycle_state'], 'not_dispatched')
        self.assertEqual(manager.deferred_integration_store.path.read_bytes(), before)
        self.assertIsNotNone(manager._interrupted_work_continuation(manager.active_service))

    def test_creating_evidence_with_foreign_owner_is_not_adopted(self):
        self.registry.prepare(A); manager = self.registry.manager(A)
        data = json.loads(manager.metadata_path.read_text())
        data.update(state='creating', workstream_id=B)
        manager.metadata_path.write_text(json.dumps(data))
        with self.assertRaises(AppServerError): self.registry.prepare(A)
        self.assertEqual(json.loads(manager.metadata_path.read_text())['workstream_id'], B)

    def test_untracked_path_whitespace_change_invalidates_ownership(self):
        self.registry.prepare(A); manager = self.registry.manager(A); store = self.registry.wip_store(A)
        store.begin(workstream_id=A, client_message_id='space-parent-request-0001',
                    workspace_status=manager.status(), integration_deferred=True, project_workspace=True)
        original = manager.project_root/'new file '; original.write_text('same bytes')
        store.finalize(workstream_id=A, client_message_id='space-parent-request-0001',
                       workspace_status=manager.status(), completion=None)
        original.rename(original.with_name('new file'))
        with self.assertRaises(DeferredIntegrationError):
            store.verify_owned(workstream_id=A, workspace_status=manager.status(), project_workspace=True)

    def test_selection_persistence_failure_closes_target_and_restores_original(self):
        manager = self.make_manager(); manager.connect(); self.edit(HUMAN)
        original_set = manager._set_active_workstream_id_unlocked
        def fail_target(identity):
            if identity == LIBRARY:
                raise OSError('Synthetic selection persistence failure')
            return original_set(identity)
        with patch.object(manager, '_set_active_workstream_id_unlocked', side_effect=fail_target):
            with self.assertRaises(OSError):
                manager.activate_grouped_workstream(workstream_id=LIBRARY, confirmed=True)
        self.assertEqual(manager.active_workstream_id, HUMAN)
        self.assertTrue(manager.active_service.hub.snapshot()['connected'])
        self.assertFalse(manager.profiles['knihovna']['service'].hub.snapshot()['connected'])
        self.assertTrue(manager.active_service.workspace.status()['dirty'])

    def test_failed_open_does_not_connect_an_originally_disconnected_profile(self):
        manager = self.make_manager()
        with patch.object(manager.workstream_threads, 'open', side_effect=AppServerError('Synthetic target failure')):
            with self.assertRaises(AppServerError):
                manager.activate_grouped_workstream(workstream_id=A, confirmed=True)
        self.assertEqual(manager.active_workstream_id, HUMAN)
        self.assertFalse(manager.active_service.hub.snapshot()['connected'])
