from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.communication.mmtx_pages_deploy import (
    GITHUB_REPOSITORY,
    MmtxPagesDeployError,
    _default_smoke_fetcher,
    publish_mmtx_pages_current_main,
)


HEAD = "a" * 40


class FakeRunner:
    def __init__(
        self,
        *,
        already_deployed: bool = False,
        origin_head: str = HEAD,
        deployment_ready_after_queries: int = 2,
    ):
        self.already_deployed = already_deployed
        self.origin_head = origin_head
        self.deployment_ready_after_queries = deployment_ready_after_queries
        self.calls: list[tuple[str, ...]] = []
        self.deployment_queries = 0

    def __call__(self, args, **_kwargs):
        command = tuple(str(item) for item in args)
        self.calls.append(command)
        if command[-2:] == ("branch", "--show-current"):
            output = "main\n"
        elif "status" in command and "--porcelain=v1" in command:
            output = ""
        elif command[-2:] == ("rev-parse", "HEAD"):
            output = HEAD + "\n"
        elif command[-2:] == ("rev-parse", "origin/main"):
            output = self.origin_head + "\n"
        elif command[:3] == ("/usr/local/bin/gh", "api", f"repos/{GITHUB_REPOSITORY}/deployments?environment=github-pages&per_page=20"):
            self.deployment_queries += 1
            deployed = (
                self.already_deployed
                or self.deployment_queries >= self.deployment_ready_after_queries
            )
            output = json.dumps([{"id": 55, "sha": HEAD}] if deployed else [])
        elif command[:3] == (
            "/usr/local/bin/gh",
            "api",
            f"repos/{GITHUB_REPOSITORY}/deployments/55/statuses",
        ):
            output = json.dumps(
                [
                    {
                        "state": "success",
                        "environment_url": "https://belisarius-mila.github.io/PythonMF/",
                    }
                ]
            )
        elif command[:3] == ("/usr/local/bin/gh", "workflow", "run"):
            output = "https://github.com/Belisarius-Mila/PythonMF/actions/runs/12345\n"
        elif command[:3] == ("/usr/local/bin/gh", "run", "watch"):
            output = "completed\n"
        elif command[:3] == ("/usr/local/bin/gh", "run", "view"):
            output = json.dumps(
                {
                    "databaseId": 12345,
                    "headSha": HEAD,
                    "status": "completed",
                    "conclusion": "success",
                    "url": "https://github.com/Belisarius-Mila/PythonMF/actions/runs/12345",
                }
            )
        else:
            raise AssertionError(f"Unexpected command: {command}")
        return subprocess.CompletedProcess(args, 0, output, "")


class MmtxPagesDeployTests(unittest.TestCase):
    def test_legacy_publication_still_passes_the_existing_strict_operation_contract(self) -> None:
        from app.communication.human_adam_operations import (
            HumanAdamOperationRequest, MMTX_PAGES_DEPLOY, execute_human_adam_operation,
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            result = publish_mmtx_pages_current_main(source_repo=Path(temp_dir),
                runner=FakeRunner(already_deployed=True), smoke_fetcher=lambda _url: 200)
        legacy = {**result, "pushed":False, "commit_count":0}
        verified = execute_human_adam_operation(HumanAdamOperationRequest(MMTX_PAGES_DEPLOY),
            workstream_id="project-mmtx", publication_authorized=True,
            production_publisher=lambda: legacy)
        self.assertEqual(verified["status"], "already_deployed")

    def test_registered_web_path_is_checked_and_unregistered_path_cannot_publish(self) -> None:
        urls = []
        with tempfile.TemporaryDirectory() as temp_dir:
            result = publish_mmtx_pages_current_main(source_repo=Path(temp_dir),
                runner=FakeRunner(already_deployed=True), expected_head=HEAD, smoke_path="to-be-to-have/",
                smoke_fetcher=lambda url: urls.append(url) or 200)
            forbidden = FakeRunner()
            with self.assertRaises(MmtxPagesDeployError):
                publish_mmtx_pages_current_main(source_repo=Path(temp_dir), runner=forbidden,
                    expected_head=HEAD, smoke_path="../private/")
            self.assertEqual(forbidden.calls, [])
        self.assertEqual(result["smoke_path"], "to-be-to-have/")
        self.assertIn("/to-be-to-have/?verify=", urls[0])

    def test_frozen_head_mismatch_cannot_trigger_any_publication(self) -> None:
        runner = FakeRunner()
        with tempfile.TemporaryDirectory() as temp_dir, self.assertRaises(MmtxPagesDeployError):
            publish_mmtx_pages_current_main(source_repo=Path(temp_dir), runner=runner,
                                          expected_head="b" * 40)
        self.assertFalse(any("workflow" in command for command in runner.calls))

    def test_vocabulary_en_catalog_path_reaches_the_publisher_and_exact_http_check(self) -> None:
        from app.communication.luna_release import PAGES_PROJECT_PATHS, release_target

        identity = "project-vocabulary-en"
        self.assertEqual(release_target(identity), "github_pages")
        for already_deployed in (False, True):
            with self.subTest(already_deployed=already_deployed), tempfile.TemporaryDirectory() as directory:
                runner = FakeRunner(already_deployed=already_deployed)
                urls = []
                result = publish_mmtx_pages_current_main(
                    source_repo=Path(directory), runner=runner, expected_head=HEAD,
                    smoke_path=PAGES_PROJECT_PATHS[identity],
                    smoke_fetcher=lambda url: urls.append(url) or 200,
                    sleeper=lambda _seconds: None,
                )
                self.assertEqual(result["main_head"], HEAD)
                self.assertEqual(result["smoke_path"], "vocabulary-en/")
                self.assertEqual(urls, [
                    f"https://belisarius-mila.github.io/PythonMF/vocabulary-en/?verify={HEAD[:12]}"
                ])
                triggered = any(call[:3] == ("/usr/local/bin/gh", "workflow", "run") for call in runner.calls)
                self.assertEqual(triggered, not already_deployed)

    def test_french_client_uses_exact_registered_path_for_new_and_existing_deployment(self):
        from app.communication.luna_release import PAGES_PROJECT_PATHS,release_target
        self.assertEqual(release_target('project-vocabulary-fr'),'github_pages')
        for existing in (False,True):
            with self.subTest(existing=existing), tempfile.TemporaryDirectory() as directory:
                urls=[];runner=FakeRunner(already_deployed=existing)
                result=publish_mmtx_pages_current_main(source_repo=Path(directory),runner=runner,
                    expected_head=HEAD,smoke_path=PAGES_PROJECT_PATHS['project-vocabulary-fr'],
                    smoke_fetcher=lambda url:urls.append(url) or 200,sleeper=lambda _:None)
                self.assertEqual(result['smoke_path'],'vocabulary-fr/')
                self.assertEqual(urls,[f'https://belisarius-mila.github.io/PythonMF/vocabulary-fr/?verify={HEAD[:12]}'])
                self.assertEqual(any(call[:3]==('/usr/local/bin/gh','workflow','run') for call in runner.calls),not existing)

    def test_vocabulary_it_uses_exact_registered_path_on_an_existing_deployment(self) -> None:
        from app.communication.luna_release import PAGES_PROJECT_PATHS
        with tempfile.TemporaryDirectory() as directory:
            urls=[]
            result=publish_mmtx_pages_current_main(source_repo=Path(directory),
                runner=FakeRunner(already_deployed=True),expected_head=HEAD,
                smoke_path=PAGES_PROJECT_PATHS['project-vocabulary-it'],
                smoke_fetcher=lambda url:urls.append(url) or 200,sleeper=lambda _:None)
            self.assertEqual(result['main_head'],HEAD)
            self.assertEqual(result['smoke_path'],'vocabulary-it/')
            self.assertEqual(urls,[f'https://belisarius-mila.github.io/PythonMF/vocabulary-it/?verify={HEAD[:12]}'])

    def test_frozen_head_is_returned_with_full_sha_and_rechecked_after_publication(self) -> None:
        runner = FakeRunner(already_deployed=True)
        with tempfile.TemporaryDirectory() as temp_dir:
            result = publish_mmtx_pages_current_main(source_repo=Path(temp_dir), runner=runner,
                expected_head=HEAD, smoke_fetcher=lambda _url: 200)
        self.assertEqual(result["main_head"], HEAD)
        self.assertEqual(sum(command[-2:] == ("rev-parse", "HEAD") for command in runner.calls), 2)

    def test_publish_triggers_exact_workflow_and_verifies_deployment_and_smoke(self) -> None:
        runner = FakeRunner()
        with tempfile.TemporaryDirectory() as temp_dir:
            result = publish_mmtx_pages_current_main(
                source_repo=Path(temp_dir),
                runner=runner,
                smoke_fetcher=lambda _url: 200,
                sleeper=lambda _seconds: None,
            )

        self.assertEqual(result["status"], "deployed")
        self.assertEqual(result["main_short"], HEAD[:12])
        self.assertEqual(result["workflow_run_id"], 12345)
        self.assertEqual(result["deployment_id"], 55)
        self.assertEqual(result["smoke_http_status"], 200)
        self.assertTrue(
            any(call[:3] == ("/usr/local/bin/gh", "workflow", "run") for call in runner.calls)
        )

    def test_current_successful_deployment_is_not_started_twice(self) -> None:
        runner = FakeRunner(already_deployed=True)
        with tempfile.TemporaryDirectory() as temp_dir:
            result = publish_mmtx_pages_current_main(
                source_repo=Path(temp_dir),
                runner=runner,
                smoke_fetcher=lambda _url: 200,
                sleeper=lambda _seconds: None,
            )

        self.assertEqual(result["status"], "already_deployed")
        self.assertEqual(result["workflow_run_id"], 0)
        self.assertFalse(any("workflow" in call for call in runner.calls))

    def test_origin_mismatch_fails_before_any_workflow(self) -> None:
        runner = FakeRunner(origin_head="b" * 40)
        with tempfile.TemporaryDirectory() as temp_dir:
            with self.assertRaises(MmtxPagesDeployError):
                publish_mmtx_pages_current_main(
                    source_repo=Path(temp_dir),
                    runner=runner,
                    smoke_fetcher=lambda _url: 200,
                    sleeper=lambda _seconds: None,
                )

        self.assertFalse(any("workflow" in call for call in runner.calls))

    def test_success_status_may_arrive_after_workflow_completion(self) -> None:
        runner = FakeRunner(deployment_ready_after_queries=4)
        with tempfile.TemporaryDirectory() as temp_dir:
            result = publish_mmtx_pages_current_main(
                source_repo=Path(temp_dir),
                runner=runner,
                smoke_fetcher=lambda _url: 200,
                deployment_attempts=5,
                sleeper=lambda _seconds: None,
            )

        self.assertEqual(result["status"], "deployed")
        self.assertEqual(runner.deployment_queries, 4)

    def test_default_smoke_uses_system_curl_tls(self) -> None:
        completed = subprocess.CompletedProcess(
            args=[],
            returncode=0,
            stdout="200",
            stderr="",
        )
        with patch(
            "app.communication.mmtx_pages_deploy.subprocess.run",
            return_value=completed,
        ) as run:
            status = _default_smoke_fetcher("https://example.test/?verify=abc")

        self.assertEqual(status, 200)
        self.assertEqual(run.call_args.args[0][0], "/usr/bin/curl")
        self.assertIn("--location", run.call_args.args[0])


class ExistingPagesVerificationTests(unittest.TestCase):
    def fixture(self):
        from app.communication.mmtx_pages_deploy import PAGES_WORKFLOW
        data={'run':{'id':123,'name':PAGES_WORKFLOW,'repository':{'full_name':GITHUB_REPOSITORY},
                     'head_sha':HEAD,'status':'completed','conclusion':'success',
                     'created_at':'2026-12-02T19:45:00Z','updated_at':'2026-12-02T19:49:00Z'},
              'deployment':{'id':456,'sha':HEAD,'environment':'github-pages','created_at':'2026-12-02T19:48:00Z'},
              'statuses':[{'state':'success','environment_url':'https://belisarius-mila.github.io/PythonMF/',
                           'log_url':f'https://github.com/{GITHUB_REPOSITORY}/actions/runs/123/job/789',
                           'created_at':'2026-12-02T19:49:00Z'}], 'http_status':b'200', 'bad_asset':False}
        files={'index.html':b'<html>synthetic</html>','app.js':b'// synthetic'}
        calls=[]
        def runner(args, **kwargs):
            calls.append(tuple(args))
            if args[:2]==['/usr/local/bin/gh','api']:
                path=args[2]
                if path.endswith('/actions/runs/123'):value=data['run']
                elif path.endswith('/deployments/456'):value=data['deployment']
                elif path.endswith('/deployments/456/statuses'):value=data['statuses']
                else:raise AssertionError(args)
                output=json.dumps(value)
            elif 'cat-file' in args:output=str(len(files[args[-1].rsplit('/',1)[1]]))
            elif 'show' in args:output=files[args[-1].rsplit('/',1)[1]]
            elif args[0]=='/usr/bin/curl':
                content=b'changed' if data['bad_asset'] else files[args[-1].rsplit('/',1)[1]]
                output=content+b'\n'+data['http_status']
            else:raise AssertionError('No mutation is allowed: '+str(args))
            return subprocess.CompletedProcess(args,0,output,b'')
        kwargs=dict(source_repo=Path('/synthetic'),target_head=HEAD,workflow_run_id=123,deployment_id=456,
                    requested_after='2026-12-02T19:44:00Z',requested_before='2026-12-02T19:47:00Z',
                    smoke_path='colors-numbers/',asset_paths=['index.html','app.js'],runner=runner)
        return data,calls,kwargs

    def test_existing_exact_run_deployment_and_assets_are_verified_using_only_reads(self):
        from app.communication.mmtx_pages_deploy import verify_existing_pages_run
        data,calls,kwargs=self.fixture()
        proof=verify_existing_pages_run(**kwargs)
        self.assertEqual(proof['main_head'],HEAD);self.assertEqual(proof['workflow_run_id'],123)
        self.assertEqual(proof['deployment_id'],456);self.assertEqual(len(proof['assets']),2)
        self.assertTrue(all('workflow' not in args and 'push' not in args and 'watch' not in args for args in calls))
        self.assertTrue(all(args[1]=='api' for args in calls if args[0].endswith('/gh')))
        self.assertTrue(all('--location' not in args for args in calls))

    def test_wrong_head_repo_workflow_time_or_deployment_cannot_attest_success(self):
        from app.communication.mmtx_pages_deploy import verify_existing_pages_run
        changes=[('run','head_sha','b'*40),('run','name','Other workflow'),('run','conclusion','failure'),
                 ('run','created_at','2026-12-02T20:00:00Z'),('run','created_at','2026-12-02T19:45:00'),
                 ('run','repository',{'full_name':'another/repository'}),('deployment','sha','c'*40),
                 ('deployment','environment','staging')]
        for area,key,value in changes:
            data,calls,kwargs=self.fixture();data[area][key]=value
            with self.subTest(key=key,value=value),self.assertRaises(MmtxPagesDeployError):
                verify_existing_pages_run(**kwargs)
            self.assertFalse(any(args[0]=='/usr/bin/curl' for args in calls))

    def test_deployment_must_link_the_same_original_run_and_canonical_public_site(self):
        from app.communication.mmtx_pages_deploy import verify_existing_pages_run
        for key,value in [('log_url',f'https://github.com/{GITHUB_REPOSITORY}/actions/runs/1234/job/789'),
                          ('environment_url','https://foreign.invalid/'),('state','failure')]:
            data,calls,kwargs=self.fixture();data['statuses'][0][key]=value
            with self.subTest(key=key),self.assertRaises(MmtxPagesDeployError):verify_existing_pages_run(**kwargs)

    def test_http_success_without_exact_bytes_or_redirect_is_not_verification(self):
        from app.communication.mmtx_pages_deploy import verify_existing_pages_run
        for key,value in [('bad_asset',True),('http_status',b'302'),('http_status',b'404')]:
            data,calls,kwargs=self.fixture();data[key]=value
            with self.subTest(key=key),self.assertRaises(MmtxPagesDeployError):verify_existing_pages_run(**kwargs)

    def test_private_traversal_duplicate_or_missing_entry_assets_stop_before_network(self):
        from app.communication.mmtx_pages_deploy import verify_existing_pages_run
        for assets in [['../private'],['index.html','index.html'],['app.js'],['https://foreign.invalid/index.html']]:
            data,calls,kwargs=self.fixture();kwargs['asset_paths']=assets
            with self.subTest(assets=assets),self.assertRaises(MmtxPagesDeployError):verify_existing_pages_run(**kwargs)
            self.assertEqual(calls,[])


if __name__ == "__main__":
    unittest.main()
