"""Private rooms tested against real public FR metadata and isolated databases."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import http.client
import json
from pathlib import Path
import random
import socket
import sqlite3
import subprocess
from tempfile import TemporaryDirectory
import threading
import unittest

from app.vocabulary_fr_multiplayer import Catalog, EclairCatalog, GameError, GameServer, Rooms, API, OFFLINE_SECONDS
from scripts.cockpit_quality_gate import node_binary


class Clock:
    def __init__(self):
        self.now = 1800000000.0

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


class RoomFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = Catalog()
        cls.uids = []
        for uid in cls.catalog.items:
            if all(cls.catalog.compatible(uid, prior) for prior in cls.uids):
                cls.uids.append(uid)
            if len(cls.uids) == 12:
                break
        assert len(cls.uids) == 12

    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.clock = Clock()
        self.path = Path(self.tmp.name) / "rooms.sqlite3"
        self.rooms = Rooms(self.path, self.catalog, clock=self.clock, shuffle=random.Random(8).shuffle)
        self.host, self.guest, self.invite = "a" * 64, "b" * 64, "c" * 64
        self.count = 0
        self.payload = {"name": "Jana", "uids": self.uids, "playerToken": self.host, "invite": self.invite, "requestId": "d" * 64}
        self.initial = self.rooms.create(self.payload)
        self.room = self.initial["room"]

    def action(self, action, token=None, **values):
        self.count += 1
        room = self.raw()
        return self.rooms.act(self.room, token or self.host, action, {"requestId": f"{self.count:064x}", "expectedRound": room["round"], "expectedStage": room["stage"], **values})

    def start(self):
        self.rooms.join(self.room, {"name": "Míla", "invite": self.invite, "playerToken": self.guest})
        return self.action("start")

    def raw(self):
        with sqlite3.connect(self.path) as conn:
            return json.loads(conn.execute("SELECT body FROM rooms WHERE id=?", (self.room,)).fetchone()[0])

    def heard(self):
        stage = self.action("sync")["stage"]
        self.clock.advance(2)
        self.action("heard", stage=stage)
        return self.action("heard", self.guest, stage=stage)

    def pair(self, a, b, token=None):
        self.action("flip", token, index=a)
        self.heard()
        self.action("flip", token, index=b)
        state = self.heard()
        self.assertEqual(state["phase"], "compare")
        self.clock.advance(1)
        state = self.action("sync")
        if state["phase"] == "reward":
            self.heard()
            state = self.action("sync")
        return state


class RoomsTests(RoomFixture):
    def test_hidden_deck_and_credentials_are_not_exposed_and_tokens_are_hashed_on_disk(self):
        serialized = json.dumps(self.initial)
        for secret in [self.host, self.invite, *self.uids]:
            self.assertNotIn(secret, serialized)
        raw = self.path.read_bytes()
        self.assertNotIn(self.host.encode(), raw)
        self.assertNotIn(self.invite.encode(), raw)
        self.assertEqual(len(self.initial["cards"]), 24)
        self.assertTrue(all(set(card) == {"index", "state"} for card in self.initial["cards"]))

    def test_create_and_join_are_idempotent_but_cannot_change_payload_or_take_other_seat(self):
        self.assertEqual(self.rooms.create(self.payload)["room"], self.room)
        with self.assertRaises(GameError):
            self.rooms.create({**self.payload, "name": "Eva"})
        joined = self.rooms.join(self.room, {"name": "Míla", "invite": self.invite, "playerToken": self.guest})
        self.assertEqual(joined["you"], 1)
        self.assertEqual(self.rooms.join(self.room, {"name": "Míla", "invite": self.invite, "playerToken": self.guest})["you"], 1)
        for invite, token in [("e" * 64, "f" * 64), (self.invite, "f" * 64), (self.invite, self.host)]:
            with self.assertRaises(GameError):
                self.rooms.join(self.room, {"name": "Cizí", "invite": invite, "playerToken": token})

    def test_only_host_can_start_when_both_players_are_present(self):
        with self.assertRaises(GameError):
            self.action("start")
        self.rooms.join(self.room, {"name": "Míla", "invite": self.invite, "playerToken": self.guest})
        with self.assertRaises(GameError):
            self.action("start", self.guest)
        self.assertEqual(self.action("start")["phase"], "choose")

    def test_flip_waits_for_both_audio_completions_and_at_least_two_seconds(self):
        self.start()
        first = self.action("flip", index=21)
        self.assertEqual(first["focus"], 21)
        self.assertEqual(sum(c["state"] == "open" for c in first["cards"]), 1)
        self.action("heard", stage=first["stage"])
        self.assertEqual(self.action("heard", self.guest, stage=first["stage"])["phase"], "reveal")
        self.clock.advance(2)
        self.assertEqual(self.action("sync")["phase"], "choose")
        second = self.action("flip", index=2)
        self.assertEqual(second["focus"], 2)
        self.clock.advance(20)
        self.action("sync", self.guest)
        self.assertEqual(self.action("heard", stage=second["stage"])["phase"], "reveal")

    def test_other_player_rapid_click_duplicate_card_and_wrong_types_are_rejected(self):
        self.start()
        for index, token in [(0, self.guest), (True, self.host), (-1, self.host), (24, self.host)]:
            with self.assertRaises(GameError):
                self.action("flip", token, index=index)
        self.action("flip", index=0)
        with self.assertRaises(GameError):
            self.action("flip", index=1)
        self.heard()
        with self.assertRaises(GameError):
            self.action("flip", index=0)

    def test_success_awards_once_repeats_same_player_and_reward_precedes_next_turn(self):
        self.start()
        deck = self.raw()["deck"]
        a, b = [i for i, uid in enumerate(deck) if uid == deck[0]]
        self.action("flip", index=a)
        self.heard()
        self.action("flip", index=b)
        self.heard()
        self.clock.advance(1)
        state = self.action("sync")
        self.assertEqual((state["phase"], state["active"], state["turns"]), ("reward", 0, 1))
        self.assertEqual(state["owners"], {deck[0]: 0})
        self.assertEqual(sum(c["state"] == "matched" for c in state["cards"]), 2)
        self.clock.advance(10)
        self.assertEqual(self.action("sync")["phase"], "reward")
        state = self.heard()
        self.assertEqual((state["phase"], state["active"]), ("choose", 0))
        with self.assertRaises(GameError):
            self.action("flip", index=a)

    def test_mismatch_changes_player_and_hides_both_identities(self):
        self.start()
        deck = self.raw()["deck"]
        state = self.pair(0, next(i for i, uid in enumerate(deck) if uid != deck[0]))
        self.assertEqual((state["active"], state["turns"], state["phase"]), (1, 1, "choose"))
        self.assertTrue(all(c["state"] == "hidden" and "uid" not in c for c in state["cards"]))

    def test_exact_retry_cannot_repeat_flip_or_reuse_id_for_different_action(self):
        self.start()
        payload = {"requestId": "e" * 64, "index": 4, "expectedRound": 1, "expectedStage": 0}
        first = self.rooms.act(self.room, self.host, "flip", payload)
        self.assertEqual(self.rooms.act(self.room, self.host, "flip", payload)["stage"], first["stage"])
        with self.assertRaises(GameError):
            self.rooms.act(self.room, self.host, "flip", {**payload, "index": 5})

    def test_concurrent_duplicate_flip_and_duplicate_ack_remain_single_actions(self):
        self.start()
        payload = {"requestId": "e" * 64, "index": 4, "expectedRound": 1, "expectedStage": 0}
        with ThreadPoolExecutor(max_workers=2) as pool:
            states = list(pool.map(lambda _: self.rooms.act(self.room, self.host, "flip", payload), range(2)))
        self.assertEqual(states[0]["stage"], states[1]["stage"])
        self.assertEqual(self.raw()["open"], [4])
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(lambda _: self.rooms.act(self.room, self.host, "heard", {"requestId": "f" * 64, "stage": states[0]["stage"], "expectedRound": 1, "expectedStage": states[0]["stage"]}), range(2)))
        self.assertEqual(self.raw()["acks"], [0])

    def test_disconnect_freezes_timers_and_resumption_requires_both_hear_again(self):
        self.start()
        self.action("flip", index=0)
        self.action("leave", self.guest)
        self.assertTrue(self.action("sync")["paused"])
        self.clock.advance(120)
        self.action("sync")
        with self.assertRaises(GameError):
            self.action("flip", index=1)
        state = self.action("ready", self.guest)
        self.assertFalse(state["paused"])
        self.assertEqual(state["phase"], "reveal")
        self.assertEqual(self.heard()["phase"], "choose")

    def test_hard_disconnect_pauses_and_changed_presence_updates_waiting_room(self):
        self.start()
        self.clock.advance(OFFLINE_SECONDS + 1)
        self.assertTrue(self.action("sync")["paused"])
        self.assertFalse(self.action("sync")["players"][1]["connected"])
        self.assertFalse(self.action("sync", self.guest)["paused"])

    def test_restart_preserves_private_access_cards_scores_and_in_progress_reward(self):
        self.start()
        deck = self.raw()["deck"]
        a, b = [i for i, uid in enumerate(deck) if uid == deck[0]]
        self.action("flip", index=a)
        self.heard()
        self.action("flip", index=b)
        self.heard()
        self.clock.advance(1)
        old = self.action("sync")
        self.rooms = Rooms(self.path, self.catalog, clock=self.clock)
        state = self.action("sync")
        self.assertEqual(state, old)
        self.assertEqual(state["phase"], "reward")
        self.heard()
        self.assertEqual(len(self.action("sync")["owners"]), 1)

    def test_all_twelve_pairs_final_reward_then_result_and_host_only_rematch(self):
        self.start()
        deck = self.raw()["deck"]
        for uid in self.uids:
            a, b = [i for i, candidate in enumerate(deck) if candidate == uid]
            self.pair(a, b)
        state = self.action("sync")
        self.assertEqual((state["phase"], len(state["owners"]), state["turns"]), ("finished", 12, 12))
        with self.assertRaises(GameError):
            self.action("rematch", self.guest)
        state = self.action("rematch")
        self.assertEqual((state["round"], state["owners"], state["turns"], state["phase"]), (2, {}, 0, "choose"))
        self.assertTrue(all(c["state"] == "hidden" for c in state["cards"]))
        self.assertEqual(set(self.raw()["deck"]), set(deck))

    def test_new_words_rematch_keeps_room_access_and_survives_restart_without_repeating(self):
        self.start()
        deck = self.raw()["deck"]
        for uid in self.uids:
            self.pair(*[i for i, candidate in enumerate(deck) if candidate == uid])
        before = self.raw()
        chosen = []
        for uid in self.catalog.items:
            if uid not in self.uids and all(self.catalog.compatible(uid, other) for other in chosen):
                chosen.append(uid)
            if len(chosen) == 12:
                break
        payload = {"requestId": "e" * 64, "expectedRound": before["round"], "expectedStage": before["stage"], "uids": chosen}
        for token, values in [(self.guest, payload), (self.host, {**payload, "uids": chosen[:11]}),
                              (self.host, {**payload, "uids": [chosen[0]] * 12}),
                              (self.host, {**payload, "uids": chosen[:-1] + ["unknown"]})]:
            with self.assertRaises(GameError):
                self.rooms.act(self.room, token, "rematch", values)
            self.assertEqual(self.raw(), before)
        state = self.rooms.act(self.room, self.host, "rematch", payload)
        self.assertEqual((state["room"], state["round"], state["phase"], state["owners"], state["turns"], state["active"]),
                         (self.room, 2, "choose", {}, 0, 0))
        after = self.raw()
        self.assertEqual(set(after["deck"]), set(chosen))
        self.assertTrue(set(after["deck"]).isdisjoint(deck))
        self.assertEqual(after["players"], before["players"])
        self.assertEqual(after["inviteHash"], before["inviteHash"])
        self.assertTrue(all(card["state"] == "hidden" and "uid" not in card for card in state["cards"]))
        self.rooms = Rooms(self.path, self.catalog, clock=self.clock)
        self.assertEqual(self.rooms.act(self.room, self.host, "rematch", payload), state)
        self.assertEqual(self.raw()["deck"], after["deck"])
        self.assertEqual(self.action("sync", self.guest)["round"], 2)
        with self.assertRaises(GameError):
            self.rooms.act(self.room, self.host, "rematch", {**payload, "requestId": "f" * 64})
        with self.assertRaises(GameError):
            self.action("rematch", uids=self.uids)
        self.assertEqual(self.raw()["deck"], after["deck"])

    def test_host_filter_restart_during_reveal_preserves_access_and_rejects_old_round(self):
        self.start()
        self.action("flip", index=0)
        before = self.raw()
        chosen = self.uids[1:] + [next(uid for uid in self.catalog.items if uid not in self.uids and all(self.catalog.compatible(uid, old) for old in self.uids[1:]))]
        payload = {"requestId": "e" * 64, "expectedRound": before["round"], "expectedStage": before["stage"], "uids": chosen}
        for token, values in [(self.guest, payload), (self.host, {k: v for k, v in payload.items() if k != "uids"}),
                              (self.host, {**payload, "uids": chosen[:11]}),
                              (self.host, {**payload, "uids": [chosen[0]] * 12})]:
            with self.assertRaises(GameError):
                self.rooms.act(self.room, token, "restart", values)
            self.assertEqual(self.raw(), before)
        state = self.rooms.act(self.room, self.host, "restart", payload)
        after = self.raw()
        self.assertEqual((state["room"], state["round"], state["phase"], state["owners"], state["turns"]), (self.room, 2, "choose", {}, 0))
        self.assertEqual(set(after["deck"]), set(chosen))
        for key in ("players", "inviteHash", "expires", "created", "catalog"):
            self.assertEqual(after[key], before[key])
        self.assertTrue(all(card["state"] == "hidden" and "uid" not in card for card in state["cards"]))
        self.assertEqual((state["reward"], state["acks"], state["focus"]), (None, [], None))
        self.rooms = Rooms(self.path, self.catalog, clock=self.clock)
        self.assertEqual(self.rooms.act(self.room, self.host, "restart", payload), state)
        for action, values in [("heard", {"stage": before["stage"]}), ("flip", {"index": 1})]:
            with self.assertRaises(GameError):
                self.rooms.act(self.room, self.guest, action, {"requestId": "f" * 64, "expectedRound": 1, "expectedStage": before["stage"], **values})
            self.assertEqual(self.raw(), after)
        self.assertEqual(self.action("sync", self.guest)["round"], 2)

    def test_filter_restart_from_reward_and_finished_clears_scores_without_new_invitation(self):
        self.start()
        deck = self.raw()["deck"]
        a, b = [i for i, uid in enumerate(deck) if uid == self.uids[0]]
        self.action("flip", index=a);self.heard();self.action("flip", index=b);self.heard()
        self.clock.advance(1)
        state = self.action("sync")
        self.assertEqual(state["phase"], "reward")
        self.assertEqual(len(state["owners"]), 1)
        state = self.action("restart", uids=self.uids)
        self.assertEqual((state["phase"], state["owners"], state["round"]), ("choose", {}, 2))
        deck = self.raw()["deck"]
        for uid in self.uids:
            self.pair(*[i for i, candidate in enumerate(deck) if candidate == uid])
        self.assertEqual(self.action("sync")["phase"], "finished")
        state = self.action("restart", uids=self.uids)
        self.assertEqual((state["round"], state["owners"], state["turns"]), (3, {}, 0))
        self.assertEqual(self.action("sync", self.guest)["round"], 3)

    def test_filter_restart_requires_started_room_and_connected_guest(self):
        with self.assertRaises(GameError):
            self.action("restart", uids=self.uids)
        self.start()
        self.action("leave", self.guest)
        before = self.raw()
        with self.assertRaises(GameError):
            self.action("restart", uids=self.uids)
        self.assertEqual(self.raw(), before)

    def test_expiry_catalog_drift_authentication_capacity_and_bad_selection(self):
        for bad in ["x", "e" * 64]:
            with self.assertRaises(GameError):
                self.rooms.act(self.room, bad, "sync")
        for uids in [self.uids[:11], self.uids + [self.uids[0]], [self.uids[0]] * 12, self.uids[:-1] + ["ven-0001"]]:
            with self.assertRaises(GameError):
                self.rooms.create({**self.payload, "uids": uids})
        limited = Rooms(self.path, self.catalog, clock=self.clock, capacity=1)
        with self.assertRaises(GameError):
            limited.create({**self.payload, "requestId": "f" * 64})
        self.clock.advance(7201)
        with self.assertRaises(GameError) as caught:
            self.action("sync")
        self.assertEqual(caught.exception.status, 410)

    def test_stale_flip_and_wrong_audio_stage_cannot_mutate_a_new_phase(self):
        self.start()
        self.action("flip", index=0)
        self.heard()
        before = self.raw()
        with self.assertRaises(GameError):
            self.rooms.act(self.room, self.host, "flip", {"index": 1, "requestId": "f" * 64, "expectedRound": 1, "expectedStage": 0})
        self.assertEqual(self.raw(), before)
        self.action("flip", index=1)
        with self.assertRaises(GameError):
            self.action("heard", stage=1)
        with self.assertRaises(GameError):
            self.action("heard", stage=True)

    def test_different_concurrent_flips_accept_only_one_and_catalog_changes_stop_resume(self):
        self.start()
        def flip(index):
            try:
                return self.rooms.act(self.room, self.host, "flip", {"index": index, "requestId": str(index + 5) * 64, "expectedRound": 1, "expectedStage": 0})
            except GameError as error:
                return error.status
        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(flip, [0, 1]))
        self.assertEqual(sum(isinstance(value, dict) for value in outcomes), 1)
        self.assertEqual(len(self.raw()["open"]), 1)
        from unittest.mock import patch
        with patch.object(self.catalog, "revision", "different"):
            with self.assertRaises(GameError) as caught:
                self.action("sync")
            self.assertEqual(caught.exception.status, 409)

    def test_only_public_media_and_client_compatible_selections_are_accepted(self):
        code = "const fs=require('node:fs'),m=require('../docs/vocabulary-fr/memory.js');const d=JSON.parse(fs.readFileSync('../docs/data/vocabulary-fr-v2.json')),a=JSON.parse(fs.readFileSync('../docs/data/vocabulary-fr-audio.json')),q=JSON.parse(fs.readFileSync('../docs/data/vocabulary-fr-quiz.json'));console.log(JSON.stringify(m.choose(d.items,a,q,()=>.5).map(i=>i.uid)));"
        selected = json.loads(subprocess.check_output([node_binary(), "-e", code], cwd=Path(__file__).resolve().parents[1], text=True))
        self.assertEqual(self.catalog.selection(selected), selected)
        self.assertFalse(self.catalog._asset("assets/vocabulary-fr-v2/../../.env"))
        self.assertFalse(self.catalog._asset("assets/vocabulary-fr-v2//image.webp"))
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)


class HTTPTests(RoomFixture):
    def test_server_binds_without_reverse_dns_and_keeps_origin_and_port(self):
        from unittest.mock import patch

        with patch("socket.getfqdn", side_effect=AssertionError("Reverse DNS must not block startup")):
            server = GameServer(("127.0.0.1", 0), self.rooms)
        self.addCleanup(server.server_close)
        self.assertEqual(server.server_name, "127.0.0.1")
        self.assertEqual(server.server_port, server.socket.getsockname()[1])
        self.assertEqual(server.origin, f"http://127.0.0.1:{server.server_port}")
        with socket.create_connection(server.server_address, timeout=1):
            pass

    def test_http_two_clients_and_isolation(self):
        server = GameServer(("127.0.0.1", 0), self.rooms)
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

        def request(path, body=None, token=None, origin=None, headers=None, method=None):
            conn = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
            values = {"Origin": origin or server.origin, "Content-Type": "application/json", **(headers or {})}
            if token:
                values["Authorization"] = "Bearer " + token
            conn.request(method or ("POST" if body is not None else "GET"), path, None if body is None else json.dumps(body), values)
            response = conn.getresponse()
            data = response.read()
            status, returned = response.status, dict(response.getheaders())
            conn.close()
            return status, data, returned

        status, raw, _ = request(API + "/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(raw)["catalog"], self.catalog.revision)
        status, raw, _ = request(API + "/" + self.room + "/join", {"name": "Míla", "invite": self.invite, "playerToken": self.guest})
        self.assertEqual((status, json.loads(raw)["you"]), (200, 1))
        status, raw, _ = request(API + "/" + self.room + "/start", {"requestId": "e" * 64, "expectedRound": 1, "expectedStage": 0}, self.host)
        self.assertEqual((status, json.loads(raw)["phase"]), (200, "choose"))
        status, raw, _ = request(API + "/" + self.room + "/flip", {"requestId": "f" * 64, "index": 3, "expectedRound": 1, "expectedStage": 0}, self.host)
        self.assertEqual(status, 200)
        state = json.loads(raw)
        self.assertEqual(state["focus"], 3)
        status, raw, headers = request(API + "/" + self.room + "/sync", {}, self.guest)
        self.assertEqual(json.loads(raw)["cards"], state["cards"])
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertNotIn("Access-Control-Allow-Origin", headers)
        self.assertEqual(request(API + "/" + self.room + "/sync", {}, "0" * 64)[0], 403)
        self.assertEqual(request(API, self.payload, origin="https://untrusted.example")[0], 403)
        self.assertEqual(request(API, self.payload, headers={"Host": "untrusted.example"})[0], 403)
        self.assertEqual(request(API, self.payload, headers={"Content-Type": "text/plain"})[0], 415)
        self.assertEqual(request(API, {"padding": "x" * 33000})[0], 413)
        payload = {"requestId": "1" * 64, "expectedRound": state["round"], "expectedStage": state["stage"], "uids": self.uids}
        self.assertEqual(request(API + "/" + self.room + "/restart", payload, self.guest)[0], 409)
        status, raw, _ = request(API + "/" + self.room + "/restart", payload, self.host)
        self.assertEqual((status, json.loads(raw)["round"], json.loads(raw)["phase"]), (200, 2, "choose"))
        status, raw, _ = request(API + "/" + self.room + "/sync", {}, self.guest)
        self.assertEqual((status, json.loads(raw)["round"], json.loads(raw)["owners"]), (200, 2, {}))
        self.assertEqual(request(API + "/" + self.room + "/restart", payload, self.host)[0], 200)
        self.assertEqual(json.loads(request(API + "/" + self.room + "/sync", {}, self.guest)[1])["round"], 2)
        for path in ["/api/server/health", "/.env", "/data/private/test", "/vocabulary-it/", "/vocabulary-fr/%2e%2e/%2e%2e/AGENTS.md"]:
            self.assertEqual(request(path)[0], 404, path)
        for path in ["/vocabulary-fr/", "/vocabulary-fr/online.html", "/vocabulary-fr/online.js", "/data/vocabulary-fr-v2.json"]:
            self.assertEqual(request(path)[0], 200, path)
        for path in (self.catalog.items[self.uids[0]][key] for key in ("image", "thumbnail", "audio")):
            status, body, _ = request("/" + path)
            self.assertEqual(status, 200, path)
            self.assertEqual(body, (self.catalog.docs / path).read_bytes())
        sound = self.catalog.items[self.uids[0]]["audio"]
        full = (self.catalog.docs / sound).read_bytes()
        for header, expected, bounds in [("bytes=0-1", full[:2], (0, 1)),
                                         ("bytes=-5", full[-5:], (len(full)-5, len(full)-1)),
                                         ("bytes=2-", full[2:], (2, len(full)-1))]:
            status, body, headers = request("/"+sound, headers={"Range": header})
            self.assertEqual((status, body), (206, expected))
            self.assertEqual(headers["Content-Range"], f"bytes {bounds[0]}-{bounds[1]}/{len(full)}")
            self.assertEqual(int(headers["Content-Length"]), len(expected))
        for header in [f"bytes={len(full)}-", "bytes=-0", "bytes=4-1", "bytes=0-1,4-5", "bytes=--", "bytes="+"9"*500+"-"]:
            status, body, headers = request("/"+sound, headers={"Range": header})
            self.assertEqual((status, body), (416, b""))
            self.assertEqual(headers["Content-Range"], f"bytes */{len(full)}")
        status, body, headers = request("/"+sound, method="HEAD", headers={"Range":"bytes=0-1"})
        self.assertEqual((status, body, headers["Content-Length"]), (206, b"", "2"))
        with self.assertRaises(ValueError):
            GameServer(("127.0.0.1", 0), self.rooms, "http://public.example")


class DuelTests(RoomFixture):
    def setUp(self):
        super().setUp()
        self.pool = [uid for uid, item in self.catalog.items.items() if item["czAudio"]][:50]
        self.payload = {**self.payload, "mode": "duel", "uids": self.pool, "requestId": "e" * 64}
        self.initial = self.rooms.create(self.payload)
        self.room = self.initial["room"]

    def open_window(self):
        state = self.action("sync")
        self.assertEqual(state["phase"], "duel_intro")
        self.clock.advance(3)
        self.action("heard", stage=state["stage"])
        state = self.action("heard", self.guest, stage=state["stage"])
        self.assertEqual(state["phase"], "duel_choose")
        self.clock.advance(state["opensAt"] - self.clock())
        return self.action("sync")

    def close_window(self):
        self.clock.advance(max(0, self.raw()["closesAt"] - self.clock()))
        self.action("closed")
        return self.action("closed", self.guest)

    def finish_sound(self):
        state = self.action("sync")
        self.clock.advance(2)
        self.action("heard", stage=state["stage"])
        return self.action("heard", self.guest, stage=state["stage"])

    def test_all_six_timing_combinations_have_server_authoritative_boundaries(self):
        for text, image in ((2, 1), (2, 2), (3, 1), (3, 2), (4, 1), (4, 2)):
            with self.subTest(text=text, image=image):
                self.action("timing", textSeconds=text, imageSeconds=image)
                if self.raw()["started"]:
                    self.action("next")
                else:
                    self.start()
                state = self.open_window()
                self.assertEqual(state["pictureAt"] - state["opensAt"], text)
                self.assertEqual(state["closesAt"] - state["pictureAt"], image)
                self.assertEqual(state["closesAt"] - state["opensAt"], text + image)
                self.clock.advance(text + image - .01)
                self.action("answer", index=0)
                self.clock.advance(.01)
                with self.assertRaises(GameError):
                    self.action("answer", self.guest, index=0)
                self.close_window()
                self.finish_sound()

    def test_timing_is_host_only_strict_and_available_before_guest_arrives(self):
        state = self.action("timing", textSeconds=4, imageSeconds=2)
        self.assertEqual((state["textSeconds"], state["imageSeconds"]), (4, 2))
        self.assertEqual(state["phase"], "waiting")
        self.start()
        for token, text, image in ((self.guest, 3, 1), (self.host, True, 1), (self.host, 2., 1),
                                   (self.host, "3", 1), (self.host, 5, 1), (self.host, 3, False),
                                   (self.host, 3, 3), (self.host, 3, None)):
            before = self.raw()
            with self.assertRaises(GameError):
                self.action("timing", token, textSeconds=text, imageSeconds=image)
            self.assertEqual(self.raw(), before)

    def test_midround_timing_is_deferred_persisted_idempotent_and_retained_on_restart(self):
        self.action("timing", textSeconds=4, imageSeconds=2)
        self.start()
        original = self.open_window()
        self.action("answer", index=0)
        raw = self.raw()
        request = {"requestId": "f" * 64, "expectedRound": raw["round"], "expectedStage": raw["stage"],
                   "textSeconds": 3, "imageSeconds": 1}
        updated = self.rooms.act(self.room, self.host, "timing", request)
        for field in ("room", "round", "stage", "question", "scores", "choices", "opensAt", "pictureAt", "closesAt"):
            self.assertEqual(updated[field], original[field], field)
        self.assertEqual(updated["ownAnswer"], 0)
        self.assertEqual(self.rooms.act(self.room, self.host, "timing", request), updated)
        with self.assertRaises(GameError):
            self.rooms.act(self.room, self.host, "timing", {**request, "textSeconds": 2})
        with self.assertRaises(GameError):
            self.action("timing", textSeconds=2, imageSeconds=1, expectedStage=-1)
        self.rooms = Rooms(self.path, self.catalog, clock=self.clock, shuffle=random.Random(8).shuffle)
        self.assertEqual(self.action("sync", self.guest)["textSeconds"], 3)
        self.close_window()
        self.finish_sound()
        self.action("next")
        state = self.open_window()
        self.assertEqual(state["pictureAt"] - state["opensAt"], 3)
        self.assertEqual(state["closesAt"] - state["opensAt"], 4)
        credentials = [(p["tokenHash"]) for p in self.raw()["players"]]
        self.action("restart", uids=self.pool)
        restarted = self.open_window()
        self.assertEqual(restarted["closesAt"] - restarted["opensAt"], 4)
        self.assertEqual([p["tokenHash"] for p in self.raw()["players"]], credentials)

    def _assert_pending_timing_survives_interruption(self, legacy=False):
        self.start()
        if legacy:
            current = self.raw()
            for key in ("textSeconds", "imageSeconds", "roundTextSeconds", "roundImageSeconds"):
                current.pop(key, None)
            with sqlite3.connect(self.path) as conn:
                conn.execute("UPDATE rooms SET body=? WHERE id=?", (json.dumps(current), self.room))
        self.open_window()
        self.action("timing", textSeconds=4, imageSeconds=2)
        self.action("leave", self.guest)
        self.action("ready", self.guest)
        repeated = self.open_window()
        self.assertEqual(repeated["pictureAt"] - repeated["opensAt"], 2)
        self.assertEqual(repeated["closesAt"] - repeated["opensAt"], 3)
        self.close_window()
        self.finish_sound()
        self.action("next")
        following = self.open_window()
        self.assertEqual(following["closesAt"] - following["opensAt"], 6)

    def test_pending_timing_preserves_interrupted_question(self):
        self._assert_pending_timing_survives_interruption()

    def test_pending_timing_preserves_interrupted_legacy_question(self):
        self._assert_pending_timing_survives_interruption(legacy=True)

    def test_old_persisted_duel_and_pairs_keep_original_defaults_and_isolation(self):
        self.start()
        current = self.raw()
        for key in ("textSeconds", "imageSeconds", "roundTextSeconds", "roundImageSeconds"):
            current.pop(key, None)
        with sqlite3.connect(self.path) as conn:
            conn.execute("UPDATE rooms SET body=? WHERE id=?", (json.dumps(current), self.room))
        state = self.open_window()
        self.assertEqual((state["textSeconds"], state["imageSeconds"]), (2, 1))
        self.assertEqual(state["pictureAt"] - state["opensAt"], 2)
        self.assertEqual(state["closesAt"] - state["opensAt"], 3)
        pairs = self.rooms.create({**self.payload, "mode": "pairs", "uids": self.uids, "requestId": "9" * 64})
        with self.assertRaises(GameError):
            self.rooms.act(pairs["room"], self.host, "timing", {"requestId": "8" * 64,
                "expectedRound": pairs["round"], "expectedStage": pairs["stage"], "textSeconds": 4, "imageSeconds": 2})

    def test_pool_keeps_all_fifty_words_and_questions_are_distinct_compatible_and_private(self):
        self.assertEqual(self.initial["pool"], self.pool)
        questions = self.raw()["questions"]
        self.assertEqual(len(questions), 12)
        self.assertEqual(len({q["target"] for q in questions}), 12)
        self.assertTrue(all(q["target"] in self.pool and len(set(q["choices"])) == 12
                            and set(q["choices"]).issubset(self.pool) for q in questions))
        for question in questions:
            self.catalog.selection(question["choices"])
        self.assertEqual(self.initial["choices"], [])
        self.assertIsNone(self.initial["target"])
        self.assertNotIn("questions", self.initial)
        joined = self.rooms.join(self.room, {"name": "Míla", "playerToken": self.guest, "invite": self.invite})
        self.assertIsNone(joined["pool"])
        self.assertEqual(self.rooms.create(self.payload)["room"], self.room)

    def test_intro_waits_three_seconds_and_both_czech_completions(self):
        state = self.start()
        self.assertEqual(state["phase"], "duel_intro")
        self.assertTrue(state["promptAudio"].endswith(".mp3"))
        self.action("heard", stage=state["stage"])
        self.clock.advance(3)
        self.assertEqual(self.action("sync")["phase"], "duel_intro")
        state = self.action("heard", self.guest, stage=state["stage"])
        self.assertEqual(state["closesAt"] - state["opensAt"], 3)
        self.assertGreater(state["opensAt"], self.clock())
        self.assertIsNone(state["target"])
        with self.assertRaises(GameError):
            self.action("answer", index=0)

    def test_timed_single_answers_are_private_until_both_windows_close_and_can_award_both(self):
        self.start()
        state = self.open_window()
        target = self.raw()["questions"][0]["target"]
        correct = state["choices"].index(target)
        state = self.action("answer", index=correct)
        self.assertEqual(state["ownAnswer"], correct)
        guest = self.action("sync", self.guest)
        self.assertIsNone(guest["ownAnswer"])
        self.assertIsNone(guest["answers"])
        self.assertIsNone(guest["target"])
        self.assertEqual(guest["scores"], [0, 0])
        self.action("answer", self.guest, index=correct)
        for token in (self.host, self.guest):
            with self.assertRaises(GameError):
                self.action("answer", token, index=correct)
        with self.assertRaises(GameError):
            self.action("closed")
        self.clock.advance(3)
        self.assertEqual(self.action("sync")["scores"], [0, 0])
        self.action("closed")
        state = self.action("closed", self.guest)
        self.assertEqual((state["phase"], state["target"], state["scores"]), ("duel_result", target, [1, 1]))
        self.assertEqual(self.action("sync")["scores"], [1, 1])

    def test_missing_or_wrong_answers_get_zero_and_late_or_noninteger_clicks_are_rejected(self):
        self.start()
        state = self.open_window()
        correct = state["choices"].index(self.raw()["questions"][0]["target"])
        for index in (True, -1, 12, "1"):
            with self.assertRaises(GameError):
                self.action("answer", index=index)
        self.action("answer", index=(correct+1) % 12)
        self.clock.advance(3)
        with self.assertRaises(GameError):
            self.action("answer", self.guest, index=correct)
        result = self.close_window()
        self.assertEqual(result["scores"], [0, 0])
        self.assertEqual(result["answers"], {"0": (correct+1) % 12})

    def test_french_result_and_both_audio_completions_precede_host_next(self):
        self.start()
        self.open_window()
        state = self.close_window()
        self.clock.advance(2)
        self.action("heard", stage=state["stage"])
        with self.assertRaises(GameError):
            self.action("next")
        state = self.action("heard", self.guest, stage=state["stage"])
        self.assertEqual(state["phase"], "duel_between")
        with self.assertRaises(GameError):
            self.action("next", self.guest)
        state = self.action("next")
        self.assertEqual((state["phase"], state["question"]), ("duel_intro", 2))

    def test_all_twelve_questions_then_same_pool_new_game_preserve_both_accesses(self):
        self.start()
        seen = set()
        for number in range(1, 13):
            state = self.open_window()
            target = self.raw()["questions"][number-1]["target"]
            self.assertNotIn(target, seen)
            seen.add(target)
            self.action("answer", index=state["choices"].index(target))
            self.close_window()
            state = self.finish_sound()
            if number < 12:
                self.assertEqual(state["phase"], "duel_between")
                self.action("next")
        self.assertEqual((state["phase"], state["scores"]), ("finished", [12, 0]))
        raw = self.raw()
        state = self.action("rematch")
        self.assertEqual((state["room"], state["round"], state["question"], state["scores"]), (self.room, 2, 1, [0, 0]))
        self.assertEqual(self.raw()["pool"], self.pool)
        self.assertEqual(self.raw()["inviteHash"], raw["inviteHash"])
        self.assertEqual([p["tokenHash"] for p in self.raw()["players"]], [p["tokenHash"] for p in raw["players"]])
        self.assertEqual(self.action("sync", self.guest)["phase"], "duel_intro")

    def test_new_filter_restart_is_host_only_atomic_and_stale_actions_cannot_affect_new_game(self):
        self.start()
        self.open_window()
        old = self.raw()
        pool = self.pool[:20]
        for token, uids in ((self.guest, pool), (self.host, pool[:11]), (self.host, pool+[pool[0]])):
            with self.assertRaises(GameError):
                self.action("restart", token, uids=uids)
            self.assertEqual(self.raw()["round"], 1)
            self.assertEqual(self.raw()["pool"], self.pool)
        request = {"requestId": "f"*64, "expectedRound": old["round"], "expectedStage": old["stage"], "uids": pool}
        state = self.rooms.act(self.room, self.host, "restart", request)
        self.assertEqual((state["round"], state["poolCount"]), (2, 20))
        self.rooms = Rooms(self.path, self.catalog, clock=self.clock)
        self.assertEqual(self.rooms.act(self.room, self.host, "restart", request)["round"], 2)
        with self.assertRaises(GameError):
            self.action("answer", expectedRound=old["round"], expectedStage=old["stage"], index=0)
        self.assertTrue(set(self.raw()["pool"]).issubset(self.pool))

    def test_disconnect_or_reload_during_window_replays_unscored_question_with_fresh_stage(self):
        self.start()
        state = self.open_window()
        self.action("answer", index=0)
        state = self.action("leave", self.guest)
        self.assertTrue(state["paused"])
        self.assertEqual(state["phase"], "duel_intro")
        self.assertGreater(state["stage"], 2)
        self.clock.advance(60)
        self.action("sync")
        self.action("ready", self.guest)
        state = self.open_window()
        self.assertEqual(state["scores"], [0, 0])
        self.assertIsNone(state["ownAnswer"])
        self.assertEqual(state["question"], 1)
        # Even if pagehide never reached the server, explicit reentry starts fresh.
        state = self.action("ready", self.guest)
        self.assertEqual(state["phase"], "duel_intro")
        self.assertIsNone(state["closesAt"])

    def test_missed_pause_still_invalidates_old_audio_ack_and_future_questions_stay_private(self):
        state = self.start()
        old_stage = state["stage"]
        self.action("heard", stage=old_stage)
        self.action("leave", self.guest)
        state = self.action("ready", self.guest)
        self.assertGreater(state["stage"], old_stage)
        self.assertEqual(state["acks"], [])
        with self.assertRaises(GameError):
            self.action("heard", stage=old_stage)
        self.assertNotIn("questions", state)
        self.assertIsNone(state["target"])

    def test_concurrent_closes_score_each_player_only_once(self):
        self.start()
        state = self.open_window()
        target = self.raw()["questions"][0]["target"]
        correct = state["choices"].index(target)
        self.action("answer", index=correct)
        self.action("answer", self.guest, index=correct)
        self.clock.advance(3)
        values = [(self.host, "a"*64), (self.guest, "b"*64)]
        with ThreadPoolExecutor(max_workers=2) as executor:
            list(executor.map(lambda v: self.rooms.act(self.room, v[0], "closed", {
                "requestId": v[1], "expectedRound":state["round"], "expectedStage":state["stage"]}), values))
        self.assertEqual(self.action("sync")["scores"], [1, 1])

    def test_lost_answer_reply_and_duplicate_close_survive_database_restart_without_double_score(self):
        self.start()
        state = self.open_window()
        correct = state["choices"].index(self.raw()["questions"][0]["target"])
        payload = {"requestId":"f"*64, "expectedRound":state["round"], "expectedStage":state["stage"], "index":correct}
        self.rooms.act(self.room, self.host, "answer", payload)
        self.rooms = Rooms(self.path, self.catalog, clock=self.clock)
        self.assertEqual(self.rooms.act(self.room, self.host, "answer", payload)["ownAnswer"], correct)
        with self.assertRaises(GameError):
            self.rooms.act(self.room, self.host, "answer", {**payload, "index":(correct+1) % 12})
        self.clock.advance(3)
        self.action("closed")
        closing = {"requestId":"1"*64, "expectedRound":state["round"], "expectedStage":state["stage"]}
        self.rooms.act(self.room, self.guest, "closed", closing)
        self.rooms = Rooms(self.path, self.catalog, clock=self.clock)
        self.assertEqual(self.rooms.act(self.room, self.guest, "closed", closing)["scores"], [1, 0])

    def test_pairs_and_duel_actions_are_isolated_and_missing_czech_audio_cannot_start(self):
        self.start()
        with self.assertRaises(GameError):
            self.action("flip", index=0)
        item = self.catalog.items[self.pool[0]]
        old = item["czAudio"]
        try:
            item["czAudio"] = None
            with self.assertRaises(GameError):
                self.catalog.duel_pool(self.pool)
        finally:
            item["czAudio"] = old

    def test_real_http_duel_two_players_timing_answers_result_and_next(self):
        server = GameServer(("127.0.0.1", 0), self.rooms)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

        def request(action, token, **extra):
            current = self.raw()
            self.count += 1
            payload = {"requestId": f"{self.count:064x}", "expectedRound": current["round"], "expectedStage": current["stage"], **extra}
            conn = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
            conn.request("POST", f"{API}/{self.room}/{action}", json.dumps(payload),
                         {"Origin": server.origin, "Content-Type": "application/json", "Authorization": "Bearer " + token})
            response = conn.getresponse()
            status, result = response.status, json.loads(response.read())
            conn.close()
            self.assertEqual(status, 200, result)
            return result

        request("join", self.guest, name="Míla", invite=self.invite, playerToken=self.guest)
        configured = request("timing", self.host, textSeconds=4, imageSeconds=2)
        self.assertEqual((configured["textSeconds"], configured["imageSeconds"]), (4, 2))
        state = request("start", self.host)
        self.clock.advance(3)
        request("heard", self.host, stage=state["stage"])
        state = request("heard", self.guest, stage=state["stage"])
        self.clock.advance(state["opensAt"] - self.clock())
        correct = state["choices"].index(self.raw()["questions"][0]["target"])
        self.assertEqual((state["pictureAt"] - state["opensAt"], state["closesAt"] - state["pictureAt"]), (4, 2))
        request("answer", self.host, index=correct)
        guest = request("sync", self.guest)
        self.assertIsNone(guest["ownAnswer"])
        self.assertIsNone(guest["answers"])
        request("answer", self.guest, index=(correct+1) % 12)
        self.clock.advance(6)
        request("closed", self.host)
        state = request("closed", self.guest)
        self.assertEqual(state["scores"], [1, 0])
        self.clock.advance(2)
        request("heard", self.host, stage=state["stage"])
        request("heard", self.guest, stage=state["stage"])
        state = request("next", self.host)
        self.assertEqual((state["question"], state["phase"]), (2, "duel_intro"))
        for filename in ("duel.html", "duel.js", "duel.css"):
            conn = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
            conn.request("GET", "/vocabulary-fr/"+filename)
            response = conn.getresponse()
            self.assertEqual(response.status, 200)
            self.assertEqual(response.read(), (self.catalog.docs/"vocabulary-fr"/filename).read_bytes())
            conn.close()


def eclair_fixture(directory, count=60, overrides=None):
    directory.mkdir();(directory / 'media').mkdir()
    media = {}
    for suffix, body in [('mp3', b'synthetic audio'), ('webp', b'synthetic picture')]:
        filename = hashlib.sha256(body).hexdigest() + '.' + suffix
        (directory / 'media' / filename).write_bytes(body);media[suffix] = filename
    rows = []
    for n in range(count):
        rows.append({'id':f'fr-pe-{n+1:04d}', 'infinitive':'parler' if n % 2 else 'fixture',
                     'promptCs':'On/ona mluví.', 'sentenceFr':'Il parle.', 'canonicalPronoun':'il',
                     'acceptedPronouns':['il','elle'], 'acceptedVerb':'parle',
                     'verbForms':['parle','parles','parle','parlons','parlez','parlent'],
                     'variants':{'il':'Il parle.','elle':'Elle parle.'}, 'audio':media['mp3'],
                     'segments':[{'text':'parler','type':'verb_image','role':'hint_only','image':media['webp']},
                                 {'text':'.','type':'text','role':'separator'}]})
    for row in rows:row.update(overrides or {})
    blob=json.dumps({'schemaVersion':1,'kind':'la-phrase-eclair-runtime-v1','rounds':rows}).encode()
    (directory/'rounds.json').write_bytes(blob)
    (directory/'manifest.json').write_text(json.dumps({'kind':'la-phrase-eclair-private-bundle-v1',
        'roundCount':count,'files':{'rounds.json':hashlib.sha256(blob).hexdigest(),
                                 **{'media/'+v:v.split('.')[0] for v in media.values()}}}))
    return EclairCatalog(directory)


def eclair_prompt_fixture(catalog, directory):
    directory.mkdir();(directory/'media').mkdir()
    body=b'synthetic Czech prompt audio';name=hashlib.sha256(body).hexdigest()+'.mp3'
    (directory/'media'/name).write_bytes(body)
    manifest={'schemaVersion':1,'kind':'la-phrase-eclair-czech-audio-v1','catalogRevision':catalog.revision,
              'voice':'cs-CZ-VlastaNeural','rate':'-10%','files':{'media/'+name:name.split('.')[0]},
              'records':{uid:{'promptCs':item['promptCs'],'spokenCs':'On nebo ona mluví.','duration':3,'audio':name}
                         for uid,item in catalog.items.items()}}
    (directory/'manifest.json').write_text(json.dumps(manifest))
    return EclairCatalog(catalog.directory,prompt_audio=directory)


class EclairTests(unittest.TestCase):
    def setUp(self):
        self.temp=TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
        self.clock=Clock();self.catalog=Catalog();self.eclair=eclair_fixture(self.root/'sentences')
        self.path=self.root/'rooms.sqlite3';self.rooms=Rooms(self.path,self.catalog,clock=self.clock,shuffle=lambda _:None,eclair=self.eclair)
        self.host,self.guest,self.invite='a'*64,'b'*64,'c'*64;self.counter=0
        self.payload={'mode':'eclair','name':'A','playerToken':self.host,'invite':self.invite,'requestId':'d'*64}
        self.initial=self.rooms.create(self.payload);self.room=self.initial['room']
        self.rooms.join(self.room,{'name':'B','playerToken':self.guest,'invite':self.invite})

    def raw(self):
        with sqlite3.connect(self.path) as c:return json.loads(c.execute('SELECT body FROM rooms WHERE id=?',(self.room,)).fetchone()[0])

    def call(self,action,who=None,**payload):
        self.counter+=1;r=self.raw()
        return self.rooms.act(self.room,who or self.host,action,{'requestId':f'{self.counter:064x}','expectedRound':r['round'],'expectedStage':r['stage'],**payload})

    def start(self):
        self.call('confirm',self.guest);self.call('start');self.call('prepared');return self.call('prepared',self.guest)

    def active(self):
        self.start();self.clock.advance(2);return self.call('sync')

    def answer(self,column,text,who=None):
        cards=self.raw()['pronounCards' if column=='pronoun' else 'verbCards']
        return self.call('answer',who,column=column,cardId=next(v['id'] for v in cards if v['text']==text
                         or (column=='pronoun' and text in EclairCatalog.pronoun_members(v['text']))))

    def finish_round(self):
        self.clock.now=self.raw()['deadlineAt'];return self.call('sync')

    def solo(self,rounds=10):
        self.solo_payload={**self.payload,'solo':True,'rounds':rounds,'requestId':'f'*64}
        self.initial=self.rooms.create(self.solo_payload);self.room=self.initial['room']
        return self.initial

    def czech_audio(self):
        previous=self.eclair.revision
        self.eclair=eclair_prompt_fixture(self.eclair,self.root/'czech')
        self.assertEqual(self.eclair.revision,previous)
        self.rooms=Rooms(self.path,self.catalog,clock=self.clock,shuffle=lambda _:None,eclair=self.eclair)

    def listening(self):
        self.czech_audio();self.call('confirm',self.guest);self.call('start')
        self.call('prepared',promptAudio=True);return self.call('prepared',self.guest,promptAudio=True)

    def test_czech_prompt_waits_for_both_actual_completions_then_gives_full_preparation_and_answer_time(self):
        state=self.listening();self.assertEqual(state['phase'],'eclair_listen')
        self.assertIsNone(state['startAt']);self.assertIsNone(state['deadlineAt'])
        self.assertTrue(state['promptAudio'].startswith('/eclair-media/'));self.assertEqual(state['pronounCards'],[])
        self.clock.advance(12);self.assertEqual(self.call('sync')['phase'],'eclair_listen')
        self.assertTrue(self.call('heard')['promptHeard'])
        self.assertFalse(self.call('sync',self.guest)['promptHeard'])
        with self.assertRaises(GameError):self.answer('pronoun','elle')
        state=self.call('heard',self.guest);self.assertEqual(state['phase'],'eclair_prepare')
        self.assertEqual(state['startAt']-self.clock(),2);self.assertEqual(state['deadlineAt']-state['startAt'],6)
        self.clock.advance(2);self.assertEqual(self.call('sync')['phase'],'eclair_active')

    def test_czech_prompt_solo_skip_is_explicit_idempotent_and_stale_heard_cannot_skip_next_round(self):
        self.czech_audio();self.solo();self.call('start');self.call('prepared',promptAudio=True)
        self.clock.advance(20);state=self.call('sync');self.assertEqual(state['phase'],'eclair_listen')
        event={'requestId':'e'*64,'expectedRound':state['round'],'expectedStage':state['stage'],'skip':True}
        state=self.rooms.act(self.room,self.host,'heard',event);self.assertEqual(state['phase'],'eclair_prepare')
        self.assertEqual(self.rooms.act(self.room,self.host,'heard',event)['startAt'],state['startAt'])
        self.finish_round();self.call('next');self.call('prepared',promptAudio=True)
        with self.assertRaises(GameError):self.call('heard',expectedRound=event['expectedRound'],expectedStage=event['expectedStage'])
        self.assertEqual(self.call('sync')['phase'],'eclair_listen');self.assertEqual(self.raw()['promptHeard'],[])

    def test_czech_audio_layer_preserves_legacy_rooms_and_mixed_clients_keep_original_preparation(self):
        self.czech_audio();self.call('confirm',self.guest);self.call('start')
        self.call('prepared');state=self.call('prepared',self.guest,promptAudio=True)
        self.assertEqual(state['phase'],'eclair_prepare');self.assertEqual(state['eclairCatalog'],self.initial['eclairCatalog'])
        with self.assertRaises(GameError):self.call('heard')
        self.finish_round();self.call('next');self.call('confirm',self.guest)
        self.call('prepared',promptAudio=True);self.assertEqual(self.call('prepared',self.guest,promptAudio=True)['phase'],'eclair_listen')

    def test_czech_prompt_reconnect_and_timing_keep_heard_state_without_shortening_current_round(self):
        self.listening();self.call('heard');self.call('timing',seconds=10);self.call('leave',self.guest)
        self.rooms=Rooms(self.path,self.catalog,clock=self.clock,shuffle=lambda _:None,eclair=self.eclair)
        state=self.call('ready');self.assertTrue(state['promptHeard']);self.assertEqual(state['phase'],'eclair_listen')
        self.call('ready',self.guest);state=self.call('heard',self.guest)
        self.assertEqual(state['roundSeconds'],6);self.assertEqual(state['deadlineAt']-state['startAt'],6)

    def test_czech_prompt_can_finish_in_an_old_room_already_loading_when_service_is_updated(self):
        self.czech_audio();self.call('confirm',self.guest);self.call('start');old=self.raw()
        for field in ('promptReady','promptHeard','promptAudioRound'):old.pop(field,None)
        with sqlite3.connect(self.path) as conn:
            conn.execute('UPDATE rooms SET body=? WHERE id=?',(json.dumps(old),self.room))
        self.call('prepared',promptAudio=True)
        self.assertEqual(self.call('prepared',self.guest,promptAudio=True)['phase'],'eclair_listen')
        self.assertTrue(self.call('heard')['promptHeard'])
        self.assertEqual(self.call('heard',self.guest)['phase'],'eclair_prepare')

    def test_czech_bundle_rejects_wrong_text_tampering_and_unsealed_media(self):
        self.czech_audio();directory=self.root/'czech';path=directory/'manifest.json';manifest=json.loads(path.read_text())
        uid=next(iter(manifest['records']));manifest['records'][uid]['promptCs']='jiné zadání';path.write_text(json.dumps(manifest))
        with self.assertRaises(ValueError):EclairCatalog(self.eclair.directory,prompt_audio=directory)
        manifest['records'][uid]['promptCs']=self.eclair.items[uid]['promptCs'];path.write_text(json.dumps(manifest))
        media=directory/next(iter(manifest['files']));media.write_bytes(b'changed')
        with self.assertRaises(ValueError):EclairCatalog(self.eclair.directory,prompt_audio=directory)
        self.assertEqual(EclairCatalog(self.eclair.directory).revision,self.eclair.revision)

    def test_czech_sealer_normalizes_only_gender_alternatives_and_preserves_base(self):
        import importlib.util
        spec=importlib.util.spec_from_file_location('eclair_sealer',Path(__file__).resolve().parents[2]/'VocabularyFR/vocabulary_fr_eclair.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        self.assertEqual(module.prompt_spoken_text('Oni/ony zpívají.'),'Oni nebo ony zpívají.')
        self.assertEqual(module.prompt_spoken_text('On/ona zpívá.'),'On nebo ona zpívá.')
        with self.assertRaises(ValueError):module.prompt_spoken_text('24/7')
        assets=self.root/'assets';assets.mkdir();body=b'synthetic Czech audio';(assets/'prompt.mp3').write_bytes(body)
        bindings={uid:{'promptCs':item['promptCs'],'spokenCs':module.prompt_spoken_text(item['promptCs']),
                      'asset':'prompt.mp3','sha256':hashlib.sha256(body).hexdigest(),'duration':1.2} for uid,item in self.eclair.items.items()}
        output=self.root/'built';module.seal_prompt_audio(self.eclair.directory,bindings,assets,output)
        self.assertEqual(EclairCatalog(self.eclair.directory,prompt_audio=output).revision,self.eclair.revision)
        with self.assertRaises(ValueError):module.seal_prompt_audio(self.eclair.directory,bindings,assets,output)
        bindings.pop(next(iter(bindings)))
        with self.assertRaises(ValueError):module.seal_prompt_audio(self.eclair.directory,bindings,assets,self.root/'incomplete')

    def test_solo_has_one_real_player_and_starts_after_only_own_preparation(self):
        state=self.solo();self.assertTrue(state['solo']);self.assertEqual(len(state['players']),1)
        self.assertEqual(state['scores'],[0]);self.assertEqual(state['confirmed'],[True])
        self.assertEqual(self.call('start')['phase'],'eclair_loading')
        self.clock.advance(5);self.assertEqual(self.call('sync')['phase'],'eclair_loading')
        state=self.call('prepared');self.assertEqual(state['phase'],'eclair_prepare')
        self.assertEqual(state['startAt']-self.clock(),2);self.assertEqual(state['deadlineAt']-state['startAt'],6)
        self.clock.advance(2);state=self.call('sync');self.assertEqual(state['phase'],'eclair_active')
        self.assertEqual(len(state['pronounCards']),6);self.assertEqual(len(state['verbCards']),6)
        for key in ('acceptedPronouns','acceptedVerb','variants','plan','sentenceFr','tokenHash','inviteHash'):
            self.assertNotIn(key,json.dumps(state))

    def test_solo_full_game_scores_once_then_rematches_without_guest_or_new_access(self):
        self.solo();self.call('start');ids=[]
        for round_index in range(1,11):
            self.call('prepared');self.clock.advance(2);state=self.call('sync')
            ids.append(self.raw()['plan'][self.raw()['question']])
            self.assertEqual(state['roundIndex'],round_index)
            self.answer('pronoun','elle');self.answer('verb','parle')
            state=self.finish_round();self.assertEqual(state['scores'],[2*round_index])
            self.assertEqual(self.call('sync')['scores'],state['scores'])
            if round_index<10:
                old=self.raw();state=self.call('next');self.assertEqual(state['phase'],'eclair_loading')
                self.assertEqual(state['round'],old['round']+1)
                with self.assertRaises(GameError):self.call('next',expectedRound=old['round'],expectedStage=old['stage'])
        self.assertEqual(len(set(ids)),10);self.assertEqual(state['phase'],'finished')
        self.assertEqual(state['maxScore'],20);self.assertEqual(state['result']['points'],[2])
        access=self.raw()['players'][0]['tokenHash'];state=self.call('rematch')
        self.assertEqual((state['phase'],state['roundIndex'],state['scores']),('eclair_loading',1,[0]))
        self.assertEqual(self.raw()['players'][0]['tokenHash'],access);self.assertEqual(state['room'],self.room)

    def test_solo_rejects_join_and_other_tokens_and_cannot_be_changed_by_create_retry(self):
        state=self.solo();self.assertEqual(self.rooms.create(self.solo_payload)['room'],state['room'])
        with self.assertRaises(GameError):self.rooms.create({**self.solo_payload,'solo':False})
        with self.assertRaises(GameError) as error:
            self.rooms.join(self.room,{'name':'B','playerToken':self.guest,'invite':self.invite})
        self.assertEqual(error.exception.status,403)
        for action in ('sync','start','prepared','timing','next'):
            with self.subTest(action=action),self.assertRaises(GameError):self.call(action,self.guest,seconds=10)
        with self.assertRaises(GameError):self.call('confirm')
        self.assertIsNone(self.raw()['players'][1])

    def test_solo_timing_restart_and_disconnect_preserve_current_round_and_own_score(self):
        self.solo();self.call('start');self.call('timing',seconds=10);state=self.call('prepared')
        self.assertEqual(state['deadlineAt']-state['startAt'],6)
        self.clock.advance(2);self.call('sync');self.answer('pronoun','elle');self.call('leave')
        self.rooms=Rooms(self.path,self.catalog,clock=self.clock,shuffle=lambda _:None,eclair=self.eclair)
        state=self.call('ready');self.assertTrue(state['ownColumns']['pronoun']['solved'])
        self.assertFalse(state['paused']);self.assertEqual(state['roundSeconds'],6)
        self.assertEqual(self.finish_round()['scores'],[1]);self.call('next');state=self.call('prepared')
        self.assertEqual(state['roundSeconds'],10);self.assertEqual(state['deadlineAt']-state['startAt'],10)

    def test_solo_flag_is_boolean_and_legacy_duo_creation_identity_stays_valid(self):
        for value in (0,1,'true',None,[]):
            with self.subTest(value=value),self.assertRaises(GameError):self.rooms.create({**self.payload,'solo':value})
        self.assertEqual(self.rooms.create(self.payload)['room'],self.initial['room'])
        state=self.raw();state.pop('solo')
        with sqlite3.connect(self.path) as conn:
            conn.execute('UPDATE rooms SET body=? WHERE id=?',(json.dumps(state),self.room))
        self.assertFalse(self.call('sync')['solo'])
        with self.assertRaises(GameError):self.call('start')
        self.assertEqual(self.start()['phase'],'eclair_prepare')

    def test_guest_confirms_initial_settings_before_host_can_start(self):
        self.assertEqual(self.initial['settings'],{'rounds':20,'seconds':6})
        with self.assertRaises(GameError):self.call('start')
        with self.assertRaises(GameError):self.call('confirm')
        self.call('confirm',self.guest)
        with self.assertRaises(GameError):self.call('timing',textSeconds=4,imageSeconds=2)
        self.assertEqual(self.call('start')['phase'],'eclair_loading')

    def test_host_timing_is_shared_persistent_idempotent_and_applies_to_next_round(self):
        self.active();self.answer('pronoun','elle');before=self.raw()
        event={'requestId':'e'*64,'expectedRound':before['round'],'expectedStage':before['stage'],'seconds':15,'rounds':50}
        state=self.rooms.act(self.room,self.host,'timing',event)
        self.assertTrue(state['timingControls']);self.assertEqual(state['settings'],{'rounds':20,'seconds':15})
        self.assertEqual(state['roundSeconds'],6)
        for key in ('startAt','deadlineAt','stage','round','plan','pronounCards','verbCards','columns','scores','players'):
            self.assertEqual(self.raw()[key],before[key],key)
        self.rooms=Rooms(self.path,self.catalog,clock=self.clock,shuffle=lambda _:None,eclair=self.eclair)
        self.rooms.act(self.room,self.host,'timing',event)
        guest=self.call('sync',self.guest);self.assertEqual(guest['settings']['seconds'],15)
        self.assertEqual(guest['deadlineAt'],before['deadlineAt'])
        self.finish_round();self.assertEqual(self.call('next')['phase'],'eclair_wait_guest')
        self.assertEqual(self.call('confirm',self.guest)['roundSeconds'],15)
        self.call('prepared');state=self.call('prepared',self.guest)
        self.assertEqual(state['deadlineAt']-state['startAt'],15);self.assertEqual(state['scores'],[1,0])
        self.assertEqual(state['room'],self.room)

    def test_timing_requires_host_valid_seconds_and_started_game(self):
        with self.assertRaises(GameError):self.call('timing',seconds=10)
        self.active()
        for seconds in (True,False,0,2,5,16,'10',10.0,None):
            with self.subTest(seconds=seconds),self.assertRaises(GameError):self.call('timing',seconds=seconds)
        with self.assertRaises(GameError) as error:self.call('timing',self.guest,seconds=10)
        self.assertEqual(error.exception.status,403)
        self.assertEqual(self.raw()['settings'],{'rounds':20,'seconds':6})

    def test_timing_during_loading_and_preparation_keeps_frozen_round(self):
        self.call('confirm',self.guest);state=self.call('start')
        self.assertEqual(self.call('timing',seconds=10)['roundSeconds'],6)
        self.call('prepared');state=self.call('prepared',self.guest)
        self.assertEqual(state['deadlineAt']-state['startAt'],6)
        self.assertEqual(state['startAt']-self.clock(),2)
        self.assertEqual(self.call('timing',seconds=8)['deadlineAt'],state['deadlineAt'])
        self.clock.advance(2);self.assertEqual(self.call('sync')['phase'],'eclair_active')

    def test_timing_at_phase_boundary_accepts_same_round_but_refuses_future_stage_or_old_round(self):
        state=self.start();self.clock.advance(2)
        changed=self.call('timing',seconds=10,expectedStage=state['stage'])
        self.assertEqual(changed['phase'],'eclair_active');self.assertEqual(changed['settings']['seconds'],10)
        for payload in ({'expectedStage':-1},{'expectedStage':changed['stage']+1},{'expectedRound':changed['round']-1}):
            with self.subTest(payload=payload),self.assertRaises(GameError):self.call('timing',seconds=15,**payload)

    def test_legacy_room_without_frozen_duration_retains_deadline_and_next_setting(self):
        self.active();before=self.raw();before.pop('roundSeconds')
        with sqlite3.connect(self.path) as conn:
            conn.execute('UPDATE rooms SET body=? WHERE id=?',(json.dumps(before),self.room))
        state=self.call('timing',seconds=4)
        self.assertEqual(state['roundSeconds'],6);self.assertEqual(state['deadlineAt'],before['deadlineAt'])
        self.assertEqual(self.raw()['roundSeconds'],6)
        self.finish_round();self.call('next');self.call('confirm',self.guest)
        self.call('prepared');state=self.call('prepared',self.guest)
        self.assertEqual(state['deadlineAt']-state['startAt'],4)

    def test_preload_barrier_two_seconds_and_same_shuffled_cards_without_answer_key(self):
        self.call('confirm',self.guest);state=self.call('start');self.call('prepared')
        self.clock.advance(5);self.assertEqual(self.call('sync')['phase'],'eclair_loading')
        state=self.call('prepared',self.guest);self.assertEqual(state['phase'],'eclair_prepare')
        self.assertEqual(state['deadlineAt']-state['startAt'],6)
        self.assertEqual(state['startAt']-self.clock(),2)
        self.assertEqual(state['pronounCards'],[]);self.assertEqual(state['verbCards'],[])
        for key in ['acceptedPronouns','acceptedVerb','variants','sentenceFr','plan','audio','target','fr-pe-']:
            self.assertNotIn(key,json.dumps(state))
        self.clock.advance(1.999);self.assertEqual(self.call('sync')['phase'],'eclair_prepare')
        self.clock.advance(.001);a=self.call('sync');b=self.call('sync',self.guest)
        self.assertEqual(a['phase'],'eclair_active');self.assertEqual(len(a['pronounCards']),6);self.assertEqual(len(a['verbCards']),6)
        self.assertEqual(a['pronounCards'],b['pronounCards']);self.assertEqual(a['verbCards'],b['verbCards'])
        self.assertEqual(len({v['id'] for v in a['verbCards']}),6)

    def test_each_player_can_score_two_and_round_keeps_full_deadline(self):
        self.active()
        for who in (self.host,self.guest):
            self.answer('pronoun','elle',who);s=self.answer('verb','parle',who)
        self.assertEqual(s['phase'],'eclair_active');self.assertEqual(s['scores'],[0,0])
        self.assertNotIn('result',s)
        result=self.finish_round();self.assertEqual(result['scores'],[2,2]);self.assertEqual(result['result']['points'],[2,2])
        self.assertEqual(result['result']['variantFr'],'Il parle.');self.assertEqual(result['result']['sentenceFr'],'Il parle.')
        self.assertEqual(result['result']['audioLabel'],'Vzor');self.assertEqual(self.call('sync')['scores'],[2,2])

    def test_zero_and_one_point_independent_of_opponent(self):
        self.active();self.answer('verb','parle');self.assertEqual(self.finish_round()['scores'],[1,0])

    def test_wrong_column_penalty_is_local_and_ignored_click_does_not_extend(self):
        self.active();s=self.answer('pronoun','je');until=s['ownColumns']['pronoun']['lockUntil']
        self.assertEqual(until,self.clock()+1)
        self.clock.advance(.2);s=self.answer('pronoun','il');self.assertFalse(s['ownColumns']['pronoun']['solved'])
        self.assertEqual(s['ownColumns']['pronoun']['lockUntil'],until)
        self.assertTrue(self.answer('verb','parle')['ownColumns']['verb']['solved'])
        self.assertFalse(self.call('sync',self.guest)['ownColumns']['pronoun']['solved'])
        self.clock.now=until;self.assertTrue(self.answer('pronoun','il')['ownColumns']['pronoun']['solved'])

    def test_duplicate_verb_text_is_accepted_for_either_card_id(self):
        self.active();cards=[v for v in self.raw()['verbCards'] if v['text']=='parle'];self.assertEqual(len(cards),2)
        self.call('answer',column='verb',cardId=cards[1]['id']);s=self.call('answer',self.guest,column='verb',cardId=cards[0]['id'])
        self.assertTrue(s['ownColumns']['verb']['solved']);self.assertEqual(self.finish_round()['scores'],[1,1])

    def test_solved_column_is_permanently_locked_and_never_loses_points(self):
        self.active();self.answer('pronoun','il');s=self.answer('pronoun','je')
        self.assertEqual(s['ownColumns']['pronoun']['chosen'],'il');self.assertEqual(self.finish_round()['scores'],[1,0])

    def test_replayed_event_is_not_scored_twice_and_reusing_id_for_other_click_is_refused(self):
        self.active();r=self.raw();card=next(v['id'] for v in r['verbCards'] if v['text']=='parle')
        payload={'requestId':'f'*64,'expectedRound':r['round'],'expectedStage':r['stage'],'column':'verb','cardId':card}
        self.rooms.act(self.room,self.host,'answer',payload);self.rooms.act(self.room,self.host,'answer',payload)
        with self.assertRaises(GameError):self.rooms.act(self.room,self.host,'answer',{**payload,'column':'pronoun'})
        self.assertEqual(self.finish_round()['scores'],[1,0])

    def test_deadline_is_exclusive_and_client_supplied_time_cannot_override_it(self):
        self.active();self.clock.now=self.raw()['deadlineAt']
        with self.assertRaises(GameError):self.answer('verb','parle')
        self.assertEqual(self.call('sync')['scores'],[0,0])

    def test_preparation_stale_round_unknown_card_and_unauthorized_player_are_refused(self):
        self.start()
        with self.assertRaises(GameError):self.answer('verb','parle')
        self.clock.advance(2);self.call('sync')
        for extra in [{'cardId':'unknown','column':'verb'}, {'cardId':self.raw()['verbCards'][0]['id'],'column':'pronoun'},
                      {'cardId':self.raw()['verbCards'][0]['id'],'column':'verb','expectedRound':999}]:
            with self.assertRaises(GameError):self.call('answer',**extra)
        with self.assertRaises(GameError):self.rooms.act(self.room,'e'*64,'sync')

    def test_host_next_requires_guest_handshake_and_double_confirm_only_advances_once(self):
        self.active();self.finish_round()
        with self.assertRaises(GameError):self.call('confirm',self.guest)
        with self.assertRaises(GameError):self.call('next',self.guest)
        s=self.call('next');self.assertEqual(s['phase'],'eclair_wait_guest')
        with self.assertRaises(GameError):self.call('confirm')
        s=self.call('confirm',self.guest);self.assertEqual((s['roundIndex'],s['phase']),(2,'eclair_loading'))
        with self.assertRaises(GameError):self.call('confirm',self.guest)

    def test_disconnect_does_not_pause_or_repeat_active_round_and_can_still_score(self):
        self.active();self.call('leave',self.guest);self.answer('verb','parle');self.clock.advance(7)
        s=self.call('ready',self.guest);self.assertEqual(s['phase'],'eclair_result');self.assertEqual(s['scores'],[1,0])
        self.assertEqual(s['roundIndex'],1);self.assertEqual(self.call('ready')['scores'],[1,0])

    def test_hidden_opponent_choices_and_current_round_points_are_private(self):
        self.active();self.answer('pronoun','elle');s=self.call('sync',self.guest)
        self.assertFalse(s['ownColumns']['pronoun']['solved']);self.assertNotIn('chosen',json.dumps(s['players']))
        self.assertEqual(s['scores'],[0,0]);self.assertNotIn('result',s)

    def test_full_game_tie_maximum_nonrepeating_ids_and_rematch_same_invitation(self):
        self.active();plan=self.raw()['plan'];self.assertEqual(len(plan),len(set(plan)))
        for index in range(20):
            for who in (self.host,self.guest):self.answer('pronoun','il',who);self.answer('verb','parle',who)
            s=self.finish_round()
            if index<19:
                self.call('sync',self.guest);self.call('next');self.call('confirm',self.guest)
                self.call('prepared');self.call('prepared',self.guest);self.clock.advance(2);self.call('sync')
        self.assertEqual((s['phase'],s['scores'],s['maxScore']),('finished',[40,40],40))
        self.call('sync',self.guest);self.call('rematch');s=self.call('confirm',self.guest)
        self.assertEqual((s['room'],s['scores'],s['roundIndex']),(self.room,[0,0],1))
        self.assertEqual(self.rooms.join(self.room,{'name':'B','invite':self.invite,'playerToken':self.guest})['you'],1)

    def test_missing_media_falls_back_but_corrupt_or_escaping_inputs_are_rejected(self):
        (self.eclair.directory/'media'/self.eclair.items[next(iter(self.eclair.items))]['audio']).unlink()
        catalog=EclairCatalog(self.eclair.directory);self.assertEqual(len(catalog.items),60)
        self.assertIsNone(catalog.href(next(iter(catalog.items.values()))['audio']))
        (self.eclair.directory/'rounds.json').write_text('{}')
        with self.assertRaises(ValueError):EclairCatalog(self.eclair.directory)

    def test_normalization_preserves_accents_reflexives_and_elision(self):
        self.assertEqual(EclairCatalog.norm('  m’appelle '),"m'appelle")
        self.assertEqual(EclairCatalog.norm('nous  appelons'),'nous appelons')
        self.assertNotEqual(EclairCatalog.norm('êtes'),EclairCatalog.norm('etes'))

    def test_explicit_gender_reflexive_forms_and_elision_use_reviewed_full_variants(self):
        reflexive=["m'appelle","t'appelles","s'appelle","nous appelons","vous appelez","s'appellent"]
        cases=[('elle',"s'appelle",reflexive,"Elle s'appelle Claire."),
               ('nous','nous appelons',reflexive,'Nous nous appelons Luc et Marc.'),
               ('je','ai',['ai','as','a','avons','avez','ont'],"J'ai un sac.")]
        for number,(pronoun,verb,forms,sentence) in enumerate(cases):
            with self.subTest(sentence=sentence):
                e=eclair_fixture(self.root/f'language-{number}',overrides={'canonicalPronoun':pronoun,
                    'acceptedPronouns':[pronoun],'acceptedVerb':verb,'verbForms':forms,
                    'sentenceFr':sentence,'variants':{pronoun:sentence}})
                self.path=self.root/f'language-{number}.sqlite3';self.rooms=Rooms(self.path,self.catalog,clock=self.clock,eclair=e)
                self.room=self.rooms.create(self.payload)['room'];self.rooms.join(self.room,{'name':'B','playerToken':self.guest,'invite':self.invite})
                self.active()
                if pronoun=='elle':
                    wrong=self.answer('pronoun','ils');self.assertFalse(wrong['ownColumns']['pronoun']['solved']);self.clock.advance(1)
                self.answer('pronoun',pronoun);self.answer('verb',verb)
                result=self.finish_round();self.assertEqual(result['scores'],[2,0]);self.assertEqual(result['result']['variantFr'],sentence)

    def test_six_pronoun_cards_merge_both_third_person_pairs_in_solo_and_duo(self):
        duo=self.active()
        self.solo();self.call('start');self.call('prepared');self.clock.advance(2);solo=self.call('sync')
        expected={'je','tu','il / elle','nous','vous','ils / elles'}
        for state in (duo,solo):
            self.assertEqual(len(state['pronounCards']),6)
            self.assertEqual({c['text'] for c in state['pronounCards']},expected)
        chosen=self.answer('pronoun','il / elle')
        self.assertTrue(chosen['ownColumns']['pronoun']['solved'])
        self.assertEqual(chosen['ownColumns']['pronoun']['chosen'],'il')

    def test_grouped_cards_resolve_exact_gender_and_complete_french_agreement(self):
        forms=['suis','es','est','sommes','êtes','sont']
        for index,(pronoun,verb,sentence) in enumerate([
            ('il','est','Il est content.'),('elle','est','Elle est contente.'),
            ('ils','sont','Ils sont prêts.'),('elles','sont','Elles sont prêtes.')]):
            with self.subTest(pronoun=pronoun):
                e=eclair_fixture(self.root/f'gender-{index}',overrides={'canonicalPronoun':pronoun,'acceptedPronouns':[pronoun],
                    'acceptedVerb':verb,'verbForms':forms,'sentenceFr':sentence,'variants':{pronoun:sentence}})
                self.path=self.root/f'gender-{index}.sqlite3';self.rooms=Rooms(self.path,self.catalog,clock=self.clock,eclair=e)
                self.room=self.rooms.create(self.payload)['room'];self.rooms.join(self.room,{'name':'B','playerToken':self.guest,'invite':self.invite})
                self.active();state=self.answer('pronoun',pronoun)
                self.assertEqual(state['ownColumns']['pronoun']['chosen'],pronoun)
                self.answer('verb',verb);result=self.finish_round()
                self.assertEqual(result['scores'],[2,0]);self.assertEqual(result['result']['variantFr'],sentence)

    def test_legacy_eight_card_round_projects_six_without_reset_and_keeps_old_answers_and_ids(self):
        self.active();legacy=self.raw()
        legacy['pronounCards']=[{'id':'legacy-'+p,'text':p} for p in EclairCatalog.PRONOUNS]
        legacy['columns'][0]['pronoun'].update(solved=True,chosen='elle')
        legacy['columns'][1]['pronoun'].update(wrong='legacy-elles',lockUntil=self.clock()+1)
        with sqlite3.connect(self.path) as conn:
            conn.execute('UPDATE rooms SET body=? WHERE id=?',(json.dumps(legacy),self.room))
        state=self.call('sync');guest=self.call('sync',self.guest)
        self.assertEqual(len(state['pronounCards']),6);self.assertEqual(state['pronounCards'],guest['pronounCards'])
        self.assertEqual(guest['ownColumns']['pronoun']['wrong'],'legacy-ils')
        for key in ('pronounCards','columns','startAt','deadlineAt','round','stage','scores'):
            self.assertEqual(self.raw()[key],legacy[key],key)
        identity=lambda players:[{k:v for k,v in p.items() if k!='seen'} for p in players]
        self.assertEqual(identity(self.raw()['players']),identity(legacy['players']))
        self.clock.advance(1)
        accepted=self.call('answer',self.guest,column='pronoun',cardId='legacy-elle')
        self.assertTrue(accepted['ownColumns']['pronoun']['solved'])
        result=self.finish_round();self.assertEqual(result['scores'],[1,1]);self.assertEqual(result['result']['variantFr'],'Elle parle.')

    def test_unavailable_small_catalog_invalid_settings_and_catalog_drift(self):
        plain=Rooms(self.root/'plain.sqlite3',self.catalog)
        with self.assertRaises(GameError):plain.create(self.payload)
        for values in [{'rounds':True},{'rounds':11},{'seconds':0},{'seconds':6.0}]:
            with self.assertRaises(GameError):self.rooms.create({**self.payload,**values})
        self.rooms.eclair=eclair_fixture(self.root/'small',6)
        with self.assertRaises(GameError):self.rooms.create({**self.payload,'requestId':'e'*64})
        with self.assertRaises(GameError):self.call('sync')

    def test_http_serves_only_opaque_media_with_range_and_never_the_answer_key(self):
        server=GameServer(('127.0.0.1',0),self.rooms)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            def get(path,headers=None):
                c=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=5)
                c.request('GET',path,headers=headers or {});r=c.getresponse();value=(r.status,r.read(),dict(r.getheaders()));c.close();return value
            status,body,_=get(API+'/health');health=json.loads(body)
            self.assertEqual(status,200);self.assertEqual(health['eclair']['roundCount'],60)
            self.assertEqual(health['games'],['pairs','duel','eclair']);self.assertNotIn('rounds',health['eclair'])
            filename=next(v for v in self.eclair.media if v.endswith('.mp3'))
            status,body,headers=get('/eclair-media/'+filename,{'Range':'bytes=0-3'})
            self.assertEqual(status,206);self.assertEqual(body,b'synt');self.assertIn('Content-Range',headers)
            for path in ['/private/vocabulary-fr-eclair/rounds.json','/eclair-media/rounds.json',
                         '/eclair-media/%2e%2e/rounds.json','/data/vocabulary-fr-eclair.json']:
                self.assertEqual(get(path)[0],404,path)
            for name in ('eclair.html','eclair.js','eclair.css'):
                status,body,_=get('/vocabulary-fr/'+name)
                self.assertEqual(status,200);self.assertEqual(body,(self.catalog.docs/'vocabulary-fr'/name).read_bytes())
        finally:
            server.shutdown();server.server_close();thread.join(5)


class ClientTests(unittest.TestCase):
    def test_real_eclair_clients_against_authoritative_http_and_injected_server_clock(self):
        import os
        from app.vocabulary_fr_multiplayer import Handler
        # Independent scenarios need independent rate-limit windows. Keep the real
        # HTTP admission guard intact; each group gets a fresh service/database.
        timing='(?:host changes shared time|finishing image preload|lost timing response|new controls stay unavailable)'
        for option,pattern in (('--test-skip-pattern',timing+'|^solo |^czech '), ('--test-name-pattern','^'+timing),
                               ('--test-name-pattern','^solo '), ('--test-name-pattern','^czech ')):
            with self.subTest(option=option,pattern=pattern):
                with TemporaryDirectory() as directory:
                    root=Path(directory);clock=Clock()
                    eclair=eclair_fixture(root/'sentences')
                    if pattern=='^czech ':eclair=eclair_prompt_fixture(eclair,root/'czech')
                    rooms=Rooms(root/'rooms.sqlite3',Catalog(),clock=clock,shuffle=lambda _:None,eclair=eclair)
                    server=GameServer(('127.0.0.1',0),rooms)
                    class ControlledHandler(Handler):
                        def do_POST(self):
                            if self.path=='/test/advance':
                                self._host()
                                value=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                                seconds=value['seconds']
                                if type(seconds) not in (int,float) or not 0<=seconds<=120:
                                    self._json({'error':'invalid test clock'},400);return
                                clock.advance(seconds);self._json({'now':clock()});return
                            super().do_POST()
                    server.RequestHandlerClass=ControlledHandler
                    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
                    try:
                        result=subprocess.run([node_binary(),'--test',option+'='+pattern,'tests/test_vocabularyfr_eclair.js'],
                            cwd=Path(__file__).resolve().parents[1],capture_output=True,text=True,timeout=90,
                            env={**os.environ,'ECLAIR_TEST_ORIGIN':server.origin})
                        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
                        self.assertIn('fail 0',result.stdout)
                    finally:
                        server.shutdown();server.server_close();thread.join(5)

    def test_real_online_client_with_two_independent_browser_fixtures(self):
        result = subprocess.run([node_binary(), "--test", "tests/test_vocabularyfr_online.js"], cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("fail 0", result.stdout)


if __name__ == "__main__":
    unittest.main()
