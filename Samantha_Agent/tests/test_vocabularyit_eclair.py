"""Italian port: real sealed media, six persons, two HTTP clients and isolation."""
from __future__ import annotations

import json
import os
from pathlib import Path
import random
import sqlite3
import subprocess
import sys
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


class Clock:
    def __init__(self):
        self.now = 1_800_000_000.0

    def __call__(self):
        return self.now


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


if __name__ == "__main__":
    unittest.main()
