"""Private service lifecycle is tested with synthetic Tailscale and launchd only."""
import copy
import hashlib
import json
from pathlib import Path
import plistlib
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from app import vocabulary_it_tailnet as t
from app.vocabulary_it_hosting import PUBLIC, SERVER, ENGINE
CLOUD = ENGINE

DNS = "fixture-mac.fixture-tail.ts.net"
ENDPOINT = DNS + ":8444"


class Runner:
    def __init__(self):
        self.serve = {"TCP": {"443": {"HTTPS": True}, "8770": {"TCPForward": "127.0.0.1:8770"}},
                      "Web": {DNS + ":443": {"Handlers": {"/": {"Proxy": "http://127.0.0.1:8770"},
                                "/camino-api": {"Proxy": "http://127.0.0.1:8767"}}}}}
        self.serve["TCP"]["8443"] = {"HTTPS": True}
        self.serve["Web"][DNS + ":8443"] = {"Handlers": {"/": {"Proxy": "http://127.0.0.1:8792"}}}
        self.actions = [];self.loaded = False;self.fail_bootstrap = False;self.alter_protected = False;self.foreign_path = False;self.lose_serve_reply = False

    def __call__(self, args):
        value = None;code = 0
        if args == [t.TAILSCALE, "status", "--json"]:
            value = {"BackendState": "Running", "Self": {"DNSName": DNS + ".", "ID": "fixture-owned-node"}}
        elif args in ([t.TAILSCALE, "serve", "status", "--json"], [t.TAILSCALE, "funnel", "status", "--json"]):value = self.serve
        elif args[:2] == ["/bin/launchctl", "print"]:
            if not self.loaded:code = 113;value = "absent"
            else:value = "path = " + ("/foreign.plist" if self.foreign_path else str(self.service.agent)) + "\npid = 12345\nstate = running\n"
        elif args[:2] == ["/bin/launchctl", "bootstrap"]:
            self.actions.append(args)
            receipt = json.loads(next((self.service.root / "requests").glob("*.json")).read_text())
            assert receipt["state"] in ("activating", "completed")
            definition = plistlib.loads(self.service.agent.read_bytes())
            assert definition["Label"] == t.LABEL and definition["KeepAlive"]
            assert "127.0.0.1" not in definition["ProgramArguments"]  # Uses the unchanged loopback default.
            if self.fail_bootstrap:raise RuntimeError("uncertain fixture bootstrap")
            self.loaded = True;value = ""
        elif args[:2] == ["/bin/launchctl", "bootout"]:
            self.actions.append(args);self.loaded = False;value = ""
        elif args == [t.TAILSCALE, "serve", "--yes", "--bg", "--https=8444", t.PROXY]:
            self.actions.append(args)
            self.serve["TCP"]["8444"] = {"HTTPS": True}
            self.serve["Web"][ENDPOINT] = {"Handlers": {"/": {"Proxy": t.PROXY}}}
            if self.alter_protected:self.serve["Web"][DNS + ":443"]["Handlers"]["/camino-api"] = {"Proxy": "http://foreign"}
            if self.lose_serve_reply:raise RuntimeError("fixture lost reply after Serve applied")
            value = ""
        else:raise AssertionError("Unexpected system action: " + str(args))
        return subprocess.CompletedProcess(args, code, value if isinstance(value, str) else json.dumps(value), "")


class TailnetTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name) / "repo";self.repo.mkdir()
        def git(*args):return subprocess.check_output(["git", "-C", str(self.repo), *args], text=True, stderr=subprocess.DEVNULL).strip()
        self.git = git;git("init", "-b", "main");git("config", "user.name", "Fixture");git("config", "user.email", "fixture@example.test")
        for name in (SERVER, CLOUD, *PUBLIC):
            path = self.repo / name
            if not path.suffix:path = path / ("eclair.html" if name.endswith("vocabulary-it") else "fixture.webp")
            path.parent.mkdir(parents=True, exist_ok=True);path.write_text("public fixture")
        git("add", "--", SERVER, CLOUD, *PUBLIC);git("commit", "-m", "fixture")
        (self.repo / ".git/info/exclude").write_text("Samantha_Agent/data/\n")
        self.head = git("rev-parse", "HEAD");self.runner = Runner()
        self.service = t.PrivateGame(self.repo, home=Path(self.temp.name) / "home", runner=self.runner);self.runner.service = self.service
        self.catalog = hashlib.sha256((self.repo / "docs/data/vocabulary-it-v2.json").read_bytes()).hexdigest()
        def export(*,repo,output,expected_head):
            output.mkdir(parents=True,exist_ok=True)
            for name in (SERVER,CLOUD,*PUBLIC):
                path=repo/name
                if not path.suffix:path=path/("eclair.html" if name.endswith("vocabulary-it") else "fixture.webp")
                target=output/path.relative_to(repo);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(path.read_bytes())
            manifest=output/"manifest.json"
            if not manifest.exists():manifest.write_text(json.dumps({"head":expected_head,"files":{SERVER:"fixture"}}))
            return json.loads(manifest.read_text())
        exporter=patch("app.vocabulary_it_tailnet.prepare_release",side_effect=export)
        exporter.start();self.addCleanup(exporter.stop)
        self.health = patch.object(self.service, "_health", side_effect=lambda origin: {"protocol": 1, "catalog": self.catalog} if self.runner.loaded else None)
        self.health.start();self.addCleanup(self.health.stop)
        self.socket = patch("app.vocabulary_it_tailnet.socket.socket");self.socket.start();self.addCleanup(self.socket.stop)

    def prepare(self, request="fixture-tailnet-0001"):
        return self.service.prepare(expected_head=self.head, request_id=request)

    def activate(self, envelope, request="fixture-tailnet-0001", **extra):
        return self.service.activate(request_id=request, plan_digest=envelope["digest"], confirmation=t.CONFIRMATION, **extra)

    def test_preparation_only_freezes_private_plan_and_does_not_install_or_change_network(self):
        before = copy.deepcopy(self.runner.serve);value = self.prepare()
        self.assertEqual(value, self.prepare());self.assertFalse(self.service.agent.exists());self.assertEqual(self.runner.actions, [])
        self.assertEqual(self.runner.serve, before);self.assertEqual(value["plan"]["origin"], "https://" + ENDPOINT)
        self.assertIn("8794", value["plan"]["definition"]["ProgramArguments"])
        self.assertEqual(value["digest"], t._digest(value["plan"]))

    def test_global_phrase_and_exact_plan_are_required_before_any_system_change(self):
        envelope = self.prepare()
        for phrase, digest in [("ano", envelope["digest"]), (t.CONFIRMATION, "a" * 64)]:
            with self.assertRaises(ValueError):self.service.activate(request_id="fixture-tailnet-0001", plan_digest=digest, confirmation=phrase)
        self.assertFalse(self.service.agent.exists());self.assertEqual(self.runner.actions, [])

    def test_activation_preserves_cockpit_camino_and_private_scope_and_is_never_replayed(self):
        envelope = self.prepare();before = copy.deepcopy(self.runner.serve)
        result = self.activate(envelope)
        self.assertTrue(result["running"]);self.assertEqual(result["operation"]["state"], "completed")
        self.assertEqual(t._without_game(self.runner.serve, ENDPOINT), t._without_game(before, ENDPOINT))
        self.assertFalse(any(self.runner.serve.get("AllowFunnel", {}).values()))
        self.assertEqual(self.service.agent.stat().st_mode & 0o777, 0o600)
        actions = list(self.runner.actions);self.assertTrue(self.activate(envelope)["running"]);self.assertEqual(self.runner.actions, actions)
        self.assertEqual(len(actions), 2)

    def test_source_or_network_changes_reject_the_old_plan_without_system_mutations(self):
        envelope = self.prepare();self.runner.serve["Web"][DNS + ":443"]["Handlers"]["/other"] = {"Proxy": "http://fixture"}
        with self.assertRaises(ValueError):self.activate(envelope)
        self.assertEqual(self.runner.actions, [])

    def test_changed_commit_rejects_activation(self):
        envelope = self.prepare();(self.repo / SERVER).write_text("updated fixture")
        self.git("add", "--", SERVER);self.git("commit", "-m", "new fixture")
        with self.assertRaises(ValueError):self.activate(envelope)
        self.assertEqual(self.runner.actions, [])

    def test_release_manifest_is_bound_to_the_plan_before_any_system_change(self):
        envelope=self.prepare();release=self.service.root/'releases'/envelope['plan']['head']
        manifest=release/'manifest.json';manifest.write_text(manifest.read_text()+'\n')
        with self.assertRaisesRegex(ValueError,'manifest changed'):self.activate(envelope)
        self.assertEqual(self.runner.actions,[])

    def test_foreign_route_launchagent_or_service_label_is_preserved(self):
        self.runner.serve["TCP"]["8444"] = {"HTTPS": True}
        with self.assertRaises(ValueError):self.prepare()
        self.runner.serve["TCP"].pop("8444")
        self.runner.loaded = True
        with self.assertRaises(ValueError):self.prepare()
        self.runner.loaded = False;self.service.agent.parent.mkdir(parents=True);self.service.agent.write_bytes(b"foreign fixture")
        with self.assertRaises(ValueError):self.prepare()
        self.assertEqual(self.service.agent.read_bytes(), b"foreign fixture");self.assertEqual(self.runner.actions, [])

    def test_funnel_enabled_anywhere_blocks_preparation(self):
        self.runner.serve["AllowFunnel"] = {DNS + ":10000": True}
        with self.assertRaises(ValueError):self.prepare()
        self.assertEqual(self.runner.actions, [])

    def test_a_late_foreign_launchagent_is_not_overwritten(self):
        envelope = self.prepare()
        original_socket = self.service.runner
        def runner(args):
            result = original_socket(args)
            if args == ["/bin/launchctl", "print", self.service.target] and (self.service.root / "active.json").exists() and not self.service.agent.exists():
                self.service.agent.parent.mkdir(parents=True,exist_ok=True);self.service.agent.write_bytes(b"late foreign fixture")
            return result
        self.service.runner=runner
        with self.assertRaises(FileExistsError):self.activate(envelope)
        self.assertEqual(self.service.agent.read_bytes(),b"late foreign fixture")
        self.assertEqual(self.runner.actions,[])

    def test_uncertain_bootstrap_stays_attention_without_retrying_launch_or_network(self):
        envelope = self.prepare();self.runner.fail_bootstrap = True
        with self.assertRaises(RuntimeError):self.activate(envelope)
        before = list(self.runner.actions);result = self.activate(envelope)
        self.assertEqual(result["state"], "attention");self.assertEqual(result["operation"]["state"], "attention")
        self.assertEqual(self.runner.actions, before);self.assertNotIn("8444", self.runner.serve["TCP"])
        with self.assertRaises(ValueError):self.prepare("fixture-tailnet-second")

    def test_lost_activation_reply_is_resolved_by_original_live_proof_without_replay(self):
        envelope=self.prepare();self.runner.lose_serve_reply=True
        with self.assertRaises(RuntimeError):self.activate(envelope)
        before=list(self.runner.actions)
        result=self.service.verify(request_id='fixture-tailnet-0001',plan_digest=envelope['digest'])
        self.assertEqual(result['operation']['state'],'completed');self.assertTrue(result['running'])
        self.assertEqual(self.runner.actions,before)

    def test_protected_route_change_is_not_hidden_or_automatically_reset(self):
        envelope = self.prepare();self.runner.alter_protected = True
        with self.assertRaises(RuntimeError):self.activate(envelope)
        self.assertEqual(self.service.status()["state"], "attention")
        self.assertEqual(self.runner.serve["Web"][DNS + ":443"]["Handlers"]["/camino-api"], {"Proxy": "http://foreign"})
        self.assertFalse(any("reset" in action for action in self.runner.actions))


    def test_status_rejects_a_reused_service_label_with_another_definition_path(self):
        value = self.prepare();self.activate(value);self.runner.foreign_path = True
        self.assertFalse(self.service.status()["running"])


if __name__ == "__main__":unittest.main()

