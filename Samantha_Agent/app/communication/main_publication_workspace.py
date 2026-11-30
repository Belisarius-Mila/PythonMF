"""Explicit canonical-main input for existing registered publication backends.

This is a source view, not an isolated editor. Its real Git remotes remain in
status. Deployment checks main itself instead of synchronizing project copies.
"""
from pathlib import Path
from app.codex_appserver import AppServerError
from app.communication.human_adam_workspace import HumanAdamWorkspaceManager, _git_output


class MainPublicationWorkspace(HumanAdamWorkspaceManager):
    def __init__(self, source_repo):
        root = Path(source_repo).resolve()
        super().__init__(source_repo=root,workspace_root=root,
                         metadata_path=root/'Samantha_Agent/data/private/communication/main_publication_view.json')

    def assert_main(self, expected_head):
        if (self.workspace_root != self.source_repo or not self._valid_workspace()
                or _git_output(self.source_repo,['branch','--show-current']) != 'main'
                or _git_output(self.source_repo,['rev-parse','HEAD']) != expected_head
                or _git_output(self.source_repo,['status','--porcelain=v1','--untracked-files=all'])):
            raise AppServerError('Publikace vyžaduje čistý kanonický main na přesném schváleném SHA.')

    def checkpoint(self, **kwargs):
        raise AppServerError('Publikační pohled nesmí vytvořit vývojový checkpoint.')

    def sync_from_main(self, **kwargs):
        raise AppServerError('Publikační pohled nesynchronizuje projektové kopie.')
