"""Italian port: real sealed media, six persons, two HTTP clients and isolation."""
from __future__ import annotations

from contextlib import contextmanager
import json
import os
from pathlib import Path
import random
import sqlite3
import subprocess
import sys
import signal
import socket
import time
from tempfile import TemporaryDirectory
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "VocabularyIT"))
from vocabulary_it_eclair import (SOURCE, ItalianCatalog, ItalianEclairCatalog, ItalianHandler,
                                  ItalianRooms, GameServer, build, load_bundle)
from app.vocabulary_fr_multiplayer import EclairCatalog, GameError
from scripts.cockpit_quality_gate import node_binary
from app.vocabulary_it_hosting import prepare_release, cockpit_italian_url, PUBLIC, SERVER, ENGINE
from unittest.mock import patch


@contextmanager
def isolated_server(command, *, stop_timeout=5):
    """Reap only this test's child and keep the original failure diagnostic."""
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    failure = None
    try:
        yield process
    except BaseException as exc:
        failure = exc
        raise
    finally:
        try:
            for stop in (lambda: process.send_signal(signal.SIGINT), process.terminate, process.kill):
                if process.poll() is None:
                    try:
                        stop()
                    except ProcessLookupError:
                        pass
                try:
                    stdout, stderr = process.communicate(timeout=stop_timeout)
                    break
                except subprocess.TimeoutExpired:
                    continue
            else:
                raise RuntimeError("Owned isolated server could not be reaped")
        except Exception as cleanup_error:
            if failure is None:
                raise
            failure.add_note(f"Owned server cleanup failed: {type(cleanup_error).__name__}")
        else:
            if failure is not None:
                failure.add_note(f"Owned server exit={process.returncode}; stdout={stdout[-2000:]!r}; stderr={stderr[-2000:]!r}")


class Clock:
    def __init__(self):
        self.now = 1_800_000_000.0

    def __call__(self):
        return self.now


@unittest.skipUnless(os.name == "posix", "POSIX child signal behavior")
class IsolatedServerCleanupTests(unittest.TestCase):
    def command(self, ready, *, ignore_term=False):
        script = (
            "import signal,sys,time; from pathlib import Path; "
            "signal.signal(signal.SIGINT,signal.SIG_IGN); "
            + ("signal.signal(signal.SIGTERM,signal.SIG_IGN); " if ignore_term else "")
            + "print('stdout fixture',flush=True); print('stderr fixture',file=sys.stderr,flush=True); "
            "Path(sys.argv[1]).write_text('ready'); time.sleep(60)"
        )
        return [sys.executable, "-I", "-B", "-c", script, str(ready)]

    def wait_ready(self, process, ready):
        deadline = time.monotonic() + 5
        while not ready.exists():
            if process.poll() is not None or time.monotonic() >= deadline:
                self.fail("Synthetic child did not become ready")
            time.sleep(.01)

    def test_ignored_sigint_is_reaped_without_failing_successful_body(self):
        with TemporaryDirectory() as directory:
            ready = Path(directory) / "ready"
            with isolated_server(self.command(ready), stop_timeout=.3) as process:
                self.wait_ready(process, ready)
            self.assertEqual(process.returncode, -signal.SIGTERM)
            self.assertIsNotNone(process.poll())
            self.assertTrue(process.stdout.closed)
            self.assertTrue(process.stderr.closed)

    def test_unresponsive_child_is_killed_and_original_failure_keeps_output(self):
        original = AssertionError("Original health readiness failure")
        with TemporaryDirectory() as directory:
            ready = Path(directory) / "ready"
            with self.assertRaises(AssertionError) as caught:
                with isolated_server(self.command(ready, ignore_term=True), stop_timeout=.3) as process:
                    self.wait_ready(process, ready)
                    raise original
            self.assertIs(caught.exception, original)
            self.assertEqual(process.returncode, -signal.SIGKILL)
            self.assertIsNotNone(process.poll())
            self.assertTrue(process.stdout.closed)
            self.assertTrue(process.stderr.closed)
            notes = "\n".join(original.__notes__)
            self.assertIn("stdout fixture", notes)
            self.assertIn("stderr fixture", notes)

    def test_early_exit_preserves_original_failure_and_child_diagnostic(self):
        original = AssertionError("Original health readiness failure")
        with self.assertRaises(AssertionError) as caught:
            with isolated_server([sys.executable, "-I", "-B", "-c",
                                  "import sys; print('early exit fixture',file=sys.stderr); sys.exit(2)"]) as process:
                process.wait(timeout=5)
                raise original
        self.assertIs(caught.exception, original)
        self.assertIn("exit=2", "\n".join(original.__notes__))
        self.assertIn("early exit fixture", "\n".join(original.__notes__))


class ItalianEclairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.bundle = Path(cls.tmp.name) / "bundle"
        cls.summary = build(cls.bundle)
        cls.eclair = load_bundle(cls.bundle)
        cls.catalog = ItalianCatalog()

    def setUp(self):
        self.local = TemporaryDirectory()
        self.addCleanup(self.local.cleanup)
        self.clock = Clock()
        self.database = Path(self.local.name) / "rooms.sqlite3"
        self.rooms = ItalianRooms(self.database, self.catalog, clock=self.clock, shuffle=lambda _: None, eclair=self.eclair)
        self.token, self.guest, self.invite = "a" * 64, "b" * 64, "c" * 64
        self.counter = 0

    def create(self, solo=False, count=10):
        self.state = self.rooms.create({"name": "Míla", "mode": "eclair", "solo": solo, "rounds": count, "seconds": 4,
                                        "playerToken": self.token, "invite": self.invite, "requestId": "d" * 64})
        return self.state

    def act(self, action, guest=False, **payload):
        self.counter += 1
        self.state = self.rooms.act(self.state["room"], self.guest if guest else self.token, action,
                                    {"requestId": f"{self.counter:064x}", "expectedRound": self.state["round"],
                                     "expectedStage": self.state["stage"], **payload})
        return self.state

    def raw(self):
        with sqlite3.connect(self.database) as conn:
            return json.loads(conn.execute("SELECT body FROM rooms WHERE id=?", (self.state["room"],)).fetchone()[0])

    def start(self, solo=False):
        self.create(solo)
        if not solo:
            self.rooms.join(self.state["room"], {"name": "Jana", "playerToken": self.guest, "invite": self.invite})
            self.act("confirm", guest=True)
        self.act("start")
        self.act("prepared", promptAudio=True)
        if not solo:
            self.assertEqual(self.state["phase"], "eclair_loading")
            self.act("prepared", guest=True, promptAudio=True)
        self.assertEqual(self.state["phase"], "eclair_listen")
        self.act("heard")
        if not solo:
            self.assertEqual(self.state["phase"], "eclair_listen")
            self.act("heard", guest=True)
        self.assertEqual(self.state["phase"], "eclair_prepare")
        self.clock.now += 2
        self.act("sync")

    def test_real_corpus_and_all_media_bindings(self):
        self.assertEqual(self.summary["roundCount"], 151)
        self.assertEqual(self.summary["verbCount"], 31)
        self.assertEqual(self.summary["promptAudio"], 151)
        source = json.loads(SOURCE.read_text())
        self.assertEqual({r["person"] for r in source["rounds"]}, set(range(6)))
        self.assertEqual(len(self.eclair.items), 151)
        self.assertEqual(len(self.eclair.prompt_audio), 151)
        for row in source["rounds"]:
            item = self.eclair.items["it-pe-" + row["sourceUid"][4:]]
            self.assertEqual(item["sentenceIt"], row["sentenceIt"])
            self.assertEqual(item["promptCs"], row["promptCs"])
            self.assertEqual(len(item["verbForms"]), 6)
            self.assertIsNotNone(self.eclair.href(item["audio"]))
            self.assertIsNotNone(self.eclair.prompt_href(item["id"]))
            self.assertTrue(any(s.get("image") for s in item["segments"]))
            continuation = "".join(s["text"] for s in item["segments"] if s.get("role") != "hint_only")
            self.assertTrue(item["sentenceIt"].endswith(continuation))

    def test_reproducible_private_build_and_no_overwrite_or_public_output(self):
        target = Path(self.local.name) / "rebuild"
        build(target)
        self.assertEqual(load_bundle(target).revision, self.eclair.revision)
        with self.assertRaises(ValueError):
            build(target)
        with self.assertRaises(ValueError):
            build(ROOT / "docs/private-eclair-test")

    def test_changed_editorial_text_is_rejected_before_output(self):
        source = json.loads(SOURCE.read_text())
        source["rounds"][0]["sentenceIt"] += " changed"
        path = Path(self.local.name) / "changed.json"
        path.write_text(json.dumps(source))
        target = Path(self.local.name) / "rejected"
        with self.assertRaisesRegex(ValueError, "identity changed"):
            build(target, source=path)
        self.assertFalse(target.exists())

    def test_changed_private_media_is_rejected(self):
        target = Path(self.local.name) / "tampered"
        build(target)
        medium = next((target / "media").iterdir())
        medium.write_bytes(medium.read_bytes() + b"changed")
        with self.assertRaisesRegex(ValueError, "changed"):
            load_bundle(target)

    def test_french_and_italian_catalogs_cannot_be_mixed(self):
        with self.assertRaises(ValueError):
            EclairCatalog(self.bundle)
        self.assertEqual(EclairCatalog.PRONOUN_GROUPS[0], ("je",))
        self.assertEqual(ItalianEclairCatalog.PRONOUN_GROUPS[0], ("io",))
        self.assertEqual(ItalianEclairCatalog.pronoun_members("lui / lei"), ("lui", "lei"))

    def test_all_persons_have_exact_conjugations_and_duplicate_sono_survives(self):
        for row in self.eclair.items.values():
            self.assertIn(row["acceptedVerb"], row["verbForms"])
            if row["infinitive"] == "essere":
                self.assertEqual(row["verbForms"].count("sono"), 2)
        for _ in range(4):
            plan = self.eclair.select(50, random.Random(_).shuffle)
            self.assertEqual(len(set(plan)), 50)
            self.assertGreaterEqual(len({self.eclair.items[i]["infinitive"] for i in plan}), 25)

    def test_solo_two_points_full_duration_and_next_round_timing(self):
        self.start(solo=True)
        self.assertEqual([c["text"] for c in self.state["pronounCards"]], ["io", "tu", "lui / lei", "noi", "voi", "loro"])
        raw = self.raw()
        item = self.eclair.items[raw["plan"][raw["question"]]]
        for column, value in (("pronoun", item["canonicalPronoun"]), ("verb", item["acceptedVerb"])):
            cards = self.state["pronounCards" if column == "pronoun" else "verbCards"]
            card = next(c for c in cards if (value in ItalianEclairCatalog.pronoun_members(c["text"]) if column == "pronoun" else c["text"] == value))
            self.act("answer", column=column, cardId=card["id"])
        self.assertEqual(self.state["scores"], [0])
        self.act("timing", seconds=10)
        self.assertEqual(self.state["roundSeconds"], 4)
        self.clock.now += 4
        self.act("sync")
        self.assertEqual(self.state["scores"], [2])
        self.assertEqual(self.state["result"]["sentenceIt"], item["sentenceIt"])
        self.assertNotIn("sentenceFr", self.state["result"])
        self.act("next")
        self.assertEqual(self.state["roundSeconds"], 10)
        self.assertEqual(self.state["roundIndex"], 2)

    def test_duo_audio_waits_for_both_and_never_leaks_the_other_answer(self):
        self.start()
        raw = self.raw()
        item = self.eclair.items[raw["plan"][0]]
        self.assertNotIn("result", self.state)
        self.assertNotIn("acceptedVerb", json.dumps(self.state))
        card = next(c for c in self.state["pronounCards"] if item["canonicalPronoun"] in ItalianEclairCatalog.pronoun_members(c["text"]))
        self.act("answer", column="pronoun", cardId=card["id"])
        guest = self.act("sync", guest=True)
        self.assertFalse(guest["ownColumns"]["pronoun"]["solved"])
        self.clock.now += 4
        self.act("sync")
        self.assertEqual(self.state["scores"], [1, 0])
        self.act("next")
        self.assertEqual(self.state["phase"], "eclair_wait_guest")
        self.act("confirm", guest=True)
        self.assertEqual(self.state["roundIndex"], 2)

    def test_personal_and_french_modes_are_not_available_on_italian_service(self):
        with self.assertRaises(GameError):
            self.rooms.create({"mode": "pairs"})
        self.create(solo=True)
        with self.assertRaises(GameError):
            self.rooms.join(self.state["room"], {"name": "Jana", "playerToken": self.guest, "invite": self.invite})

    def test_real_http_clients_and_private_files(self):
        clock = self.clock
        class ControlledHandler(ItalianHandler):
            def do_POST(self):
                if self.path == "/test/advance":
                    self._host()
                    seconds = json.loads(self.rfile.read(int(self.headers["Content-Length"])))["seconds"]
                    if type(seconds) not in (int, float) or not 0 <= seconds <= 120:
                        self._json({"error": "invalid test clock"}, 400)
                        return
                    clock.now += seconds
                    self._json({"now": clock()})
                    return
                super().do_POST()
        server = GameServer(("127.0.0.1", 0), self.rooms, handler=ControlledHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with urlopen(server.origin + ItalianHandler.API + "/health") as response:
                health = json.load(response)
            self.assertEqual(health["games"], ["eclair"])
            self.assertEqual(health["eclair"]["roundCount"], 151)
            for request in (Request(server.origin + ItalianHandler.API, data=b"{}", headers={"Content-Type": "application/json"}),
                            Request(server.origin + ItalianHandler.API + "/health", headers={"Host": "untrusted.invalid"})):
                with self.assertRaises(HTTPError) as exc:
                    urlopen(request)
                self.assertEqual(exc.exception.code, 403)
            for path in ("/private/rounds.json", "/vocabulary-it/rounds.json", "/api/vocabulary-fr/rooms/health", "/vocabulary-fr/eclair.html"):
                with self.subTest(path=path), self.assertRaises(HTTPError) as exc:
                    urlopen(server.origin + path)
                self.assertEqual(exc.exception.code, 404)
            media = next(n for n in self.eclair.media if n.endswith(".mp3"))
            with urlopen(Request(server.origin + "/eclair-media/" + media, headers={"Range": "bytes=0-31"})) as response:
                self.assertEqual(response.status, 206)
                self.assertEqual(len(response.read()), 32)
            result = subprocess.run([node_binary(), "--test", "tests/test_vocabularyit_eclair.js"],
                                     cwd=ROOT / "Samantha_Agent", capture_output=True, text=True, timeout=90,
                                     env={**os.environ, "ECLAIR_IT_ORIGIN": server.origin})
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("fail 0", result.stdout)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(5)

    def test_isolated_committed_export_runs_with_real_private_corpus_and_https_origin(self):
        repo = Path(self.local.name) / "repo"
        repo.mkdir()
        def git(*args):
            return subprocess.check_output(["git", "-C", str(repo), *args], text=True, stderr=subprocess.DEVNULL).strip()
        git("init", "-b", "main");git("config", "user.name", "Fixture");git("config", "user.email", "fixture@example.test")
        for name in (SERVER, ENGINE, *PUBLIC):
            relative = name
            if not Path(name).suffix:
                relative += "/" + ("eclair.html" if name == "docs/vocabulary-it" else "fixture.webp")
            path = repo / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            original = ROOT / relative
            path.write_bytes(original.read_bytes() if original.is_file() else b"fixture")
        git("add", "--", SERVER, ENGINE, *PUBLIC);git("commit", "-m", "fixture")
        head = git("rev-parse", "HEAD")
        output = Path(self.local.name) / "export"
        result = prepare_release(repo=repo, output=output, expected_head=head, eclair_bundle=self.bundle)
        self.assertEqual(result, prepare_release(repo=repo, output=output, expected_head=head))
        self.assertTrue(all(not name.startswith(("docs/vocabulary-fr/", "docs/private/")) for name in result["files"]))
        self.assertTrue((output / "private/vocabulary-it-eclair/rounds.json").is_file())
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0));port = probe.getsockname()[1]
        origin = "https://fixture.fixture-tail.ts.net:8444"
        with isolated_server([sys.executable, "-I", "-B", str(output / SERVER), "--port", str(port), "--database", str(Path(self.local.name) / "isolated.sqlite3"),
                              "--bundle", str(output / "private/vocabulary-it-eclair"), "--public-origin", origin]) as process:
            deadline = time.monotonic() + 10
            while True:
                try:
                    request = Request(f"http://127.0.0.1:{port}/api/vocabulary-it/rooms/health", headers={"Host": origin.split("//")[1]})
                    with urlopen(request, timeout=1) as response:
                        health = json.load(response)
                    break
                except OSError:
                    if process.poll() is not None or time.monotonic() > deadline:
                        self.fail("Isolated Italian service failed to start")
                    time.sleep(.05)
            self.assertEqual(health["eclair"]["roundCount"], 151)
            self.assertTrue(health["eclair"]["promptAudio"])
        self.assertEqual(result, prepare_release(repo=repo, output=output, expected_head=head))
        extra = output / "unexpected.txt"
        extra.write_text("must reject")
        with self.assertRaises(ValueError):
            prepare_release(repo=repo, output=output, expected_head=head)

    def test_actual_cockpit_catalog_routes_italian_trainer_to_service_helper(self):
        from app import cockpit

        original = next(item for item in cockpit.WEB_APP_CATALOG
                        if item["id"] == "vocabulary-it-trainer")
        private_link = original["url"] + "#onlineOrigin=https%3A%2F%2Ffixture.fixture-tail.ts.net%3A8444"
        with patch("app.cockpit.cockpit_french_url", side_effect=lambda url, repo: url), \
                patch("app.cockpit.cockpit_italian_url", return_value=private_link) as italian:
            apps = cockpit.web_apps_catalog()["apps"]
        item = next(item for item in apps if item["id"] == "vocabulary-it-trainer")
        italian.assert_called_once_with(original["url"], cockpit.GIT_ROOT)
        self.assertEqual(item["url"], private_link)
        self.assertEqual(item["title"], original["title"])

    def test_cockpit_link_requires_verified_italian_service(self):
        original = "https://example.test/vocabulary-it/#learner=A"
        with patch("app.vocabulary_it_tailnet.PrivateGame.status", return_value={"running": False}):
            self.assertEqual(cockpit_italian_url(original, ROOT), original)
        with patch("app.vocabulary_it_tailnet.PrivateGame.status", return_value={"running": True, "origin": "https://fixture.fixture-tail.ts.net:8444"}):
            result = cockpit_italian_url(original, ROOT)
            self.assertIn("learner=A", result)
            self.assertIn("onlineOrigin=https", result)


if __name__ == "__main__":
    unittest.main()
