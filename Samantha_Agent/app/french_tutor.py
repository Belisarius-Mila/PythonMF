"""Private, fixed-learner lesson foundation. No agent, shell, development or network tools.

Every explicit action is one SQLite transaction, bound to an immutable request ID
and lesson revision. Reads never create storage. Source vocabulary is read-only.
"""
from __future__ import annotations

from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import time

from app.french_tutor_curriculum import TOPICS, exercises, grammar, normalize, skill_label
from app.french_tutor_options import LessonOptions, THEMES, TENSES

PROJECT_ROOT = Path(__file__).resolve().parents[1]
LEARNER = "jana"
CURRICULUM_VERSION = "foundation-1"


from app.french_tutor_protocol import TutorError, TutorConflict, identifier, encode
from app.french_tutor_live import TutorLiveMixin
from app.french_tutor_teacher import CodexFrenchTeacher
from app.french_tutor_voice import FrenchTutorVoice


class FrenchTutor(TutorLiveMixin):
    def __init__(self, root: Path | None = None, *, catalog: Path | None = None,
                 audio_manifest: Path | None = None, assets_root: Path | None = None, clock=time.time, teacher=None, voice=None, release_admission=None, verb_catalog=None):
        self.root = root or PROJECT_ROOT / "data/private/french_tutor"
        self.db = self.root / "lessons.sqlite3"
        self.clock = clock
        self.teacher = teacher or CodexFrenchTeacher()
        self.voice = voice or FrenchTutorVoice()
        from app.french_tutor_activity import admission
        self.release_admission = release_admission or admission
        catalog = catalog or PROJECT_ROOT.parent / "docs/data/vocabulary-fr-v2.json"
        raw = catalog.read_bytes()
        self.catalog_revision = hashlib.sha256(raw).hexdigest()
        content = json.loads(raw)
        self.items = [dict(uid=i["uid"], fr=i["fr"], cz=i["cz"], partOfSpeech=i.get("partOfSpeech",[]), lemma=i.get("lemma")) for i in content["items"]
                      if i.get("active") is True and re.fullmatch(r"vfr-\d{4,8}", i.get("uid", ""))
                      and isinstance(i.get("fr"), str) and isinstance(i.get("cz"), str)
                      and i["fr"].strip() and i["cz"].strip()]
        if len({i["uid"] for i in self.items}) != len(self.items):
            raise TutorError("Slovník má duplicitní identitu kartičky.")
        self.lesson_options = LessonOptions(self.items,verb_catalog)
        self.assets_root = assets_root or PROJECT_ROOT.parent / "docs"
        manifest = audio_manifest or PROJECT_ROOT.parent / "docs/data/vocabulary-fr-audio.json"
        self.audio = json.loads(manifest.read_text()) if manifest.is_file() else {}

    def _safe_storage(self):
        if self.root.is_symlink() or self.db.is_symlink():
            raise TutorError("Soukromé úložiště učitele není dostupné.")

    @contextmanager
    def _connect(self, *, write=False):
        self._safe_storage()
        if write:
            self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
            self.root.chmod(0o700)
        con = sqlite3.connect(self.db if write else self.db.as_uri() + "?mode=ro", uri=not write,
                              timeout=15, isolation_level=None)
        con.row_factory = sqlite3.Row
        try:
            if write:
                self.db.chmod(0o600)
                con.execute("BEGIN IMMEDIATE")
                con.execute("CREATE TABLE IF NOT EXISTS lessons (id TEXT PRIMARY KEY, learner TEXT NOT NULL, topic TEXT NOT NULL, revision INTEGER NOT NULL, position INTEGER NOT NULL, snapshot TEXT NOT NULL, queue TEXT NOT NULL, hinted INTEGER NOT NULL, created REAL NOT NULL, updated REAL NOT NULL)")
                con.execute("CREATE TABLE IF NOT EXISTS attempts (lesson TEXT NOT NULL, position INTEGER NOT NULL, request_id TEXT UNIQUE NOT NULL, answer TEXT NOT NULL, evaluation TEXT NOT NULL, created REAL NOT NULL, PRIMARY KEY (lesson,position))")
                con.execute("CREATE TABLE IF NOT EXISTS progress (skill TEXT PRIMARY KEY, attempts INTEGER NOT NULL, independent INTEGER NOT NULL, helped INTEGER NOT NULL, misses INTEGER NOT NULL, checks INTEGER NOT NULL, due REAL NOT NULL, last_seen REAL NOT NULL)")
                con.execute("CREATE TABLE IF NOT EXISTS messages (lesson TEXT NOT NULL, role TEXT NOT NULL, text TEXT NOT NULL, created REAL NOT NULL)")
                con.execute("CREATE TABLE IF NOT EXISTS operations (id TEXT PRIMARY KEY, digest TEXT NOT NULL, lesson TEXT NOT NULL, revision INTEGER NOT NULL)")
                self._live_schema(con)
            yield con
            if write:
                con.commit()
        except Exception:
            if write:
                con.rollback()
            raise
        finally:
            con.close()

    def _lesson(self, con, lesson_id=None):
        if lesson_id:
            row = con.execute("SELECT * FROM lessons WHERE learner=? AND id=?", (LEARNER, lesson_id)).fetchone()
        else:
            row = con.execute("SELECT * FROM lessons WHERE learner=? ORDER BY created DESC, rowid DESC LIMIT 1", (LEARNER,)).fetchone()
        if row is None:
            raise TutorError("Lekci se nepodařilo dohledat.")
        return row

    def _base(self):
        return {"learner": "Jana", **self._live_flags(), "chat": [], "proposal": None,
                "catalog_revision": self.catalog_revision, "vocabulary_count": len(self.items), "pending_operations": [],
                "totals": {key: 0 for key in ("attempts", "independent", "helped", "misses", "checks")},
                "topics": [{"id":k,"title":v,"planning":k not in {'vocabulary','sentences','verbs'}} for k,v in THEMES.items()],
                "verbs": self.lesson_options.public(), "tenses":[{"id":k,"title":v} for k,v in TENSES.items()],
                "conjugation_revision":self.lesson_options.revision,
                "lesson": None, "progress": [], "history": []}

    def _state(self, con, row=None):
        data = self._base()
        now = self.clock()
        data["totals"] = dict(con.execute("SELECT coalesce(sum(attempts),0) AS attempts, coalesce(sum(independent),0) AS independent, coalesce(sum(helped),0) AS helped, coalesce(sum(misses),0) AS misses, coalesce(sum(checks),0) AS checks FROM progress").fetchone())
        data["progress"] = [dict(skill=r["skill"], label=skill_label(r["skill"], self.items), attempts=r["attempts"], independent=r["independent"],
                                  helped=r["helped"], misses=r["misses"], checks=r["checks"], due=r["due"], ready=r["due"] <= now)
                            for r in con.execute("SELECT * FROM progress ORDER BY due,skill LIMIT 100")]
        data["history"] = [dict(id=r["id"], topic=json.loads(r["snapshot"]).get("title",r["topic"]), created=r["created"],
                                 status=(r["status"] if "status" in r.keys() and r["status"]!="active" else "completed" if self._closed(r) else "active"),
                                 answered=con.execute("SELECT count(*) FROM attempts WHERE lesson=?",(r["id"],)).fetchone()[0])
                           for r in con.execute("SELECT * FROM lessons WHERE learner=? ORDER BY created DESC,rowid DESC LIMIT 10", (LEARNER,))]
        if row is None:
            try:
                row = self._lesson(con)
            except TutorError:
                return self._augment_state(con,data)
        snapshot, queue, pos = json.loads(row["snapshot"]), json.loads(row["queue"]), row["position"]
        complete = self._closed(row)
        ex = None if complete else snapshot["exercises"][queue[pos]]
        attempt = con.execute("SELECT answer,evaluation FROM attempts WHERE lesson=? AND position=?", (row["id"], pos)).fetchone()
        public_ex = None if ex is None else {k: ex[k] for k in ("key", "uid", "topic", "prompt", "instruction")}
        if public_ex:
            public_ex['prompt_language']=ex.get('prompt_language','cs' if row['topic'] in {'vocabulary','sentences'} else 'fr')
            public_ex["audio_url"] = f"/api/french-tutor/audio/{ex['uid']}" if self._audio_path(ex["uid"]) else None
            if row["hinted"] or attempt:
                public_ex["hint"] = ex["hint"]
                if ex.get("hint_explanation"):public_ex["hint_explanation"]=ex["hint_explanation"]
        explanation = snapshot.get("grammar") or grammar(row["topic"])
        if not (row["hinted"] or attempt):
            explanation = {"title": explanation["title"], "hidden": True}
        data["lesson"] = dict(id=row["id"], topic=row["topic"], revision=row["revision"], position=pos,
                              total=len(queue), complete=complete, closed=(row["status"] != "active" if "status" in row.keys() else False),
                              title=snapshot.get("title", row["topic"]), hinted=bool(row["hinted"]), exercise=public_ex,
                              catalog_revision=snapshot["catalog_revision"], grammar=explanation,
                              evaluation=json.loads(attempt["evaluation"]) if attempt else None,
                              answer=attempt["answer"] if attempt else None,
                              messages=[dict(role=r["role"], text=r["text"]) for r in con.execute("SELECT role,text FROM (SELECT rowid,role,text FROM messages WHERE lesson=? ORDER BY rowid DESC LIMIT 30) ORDER BY rowid", (row["id"],))])
        return self._augment_state(con,data)

    def state(self):
        self._safe_storage()
        if not self.db.exists():
            return self._base()
        with self._connect() as con:
            con.execute("BEGIN")
            return self._state(con)

    def operation(self, request_id):
        identifier(request_id)
        self._safe_storage()
        observation=self._recover_teacher_operation(request_id)
        if not self.db.exists():
            return {"recorded": False}
        with self._connect() as con:
            con.execute("BEGIN")
            row = con.execute("SELECT lesson,revision FROM operations WHERE id=?", (request_id,)).fetchone()
            receipt={"recorded": True, "state": self._state(con)} if row else self._effect_receipt(con,request_id) or {"recorded": False}
            if observation=='running':
                from app.french_tutor_teacher import PREPARING_MESSAGE
                receipt.update(pending=True,unknown=False)
                receipt['operation'].update(status='sending',message=PREPARING_MESSAGE)
            return receipt

    def action(self, action: str, data: dict):
        if not isinstance(data,dict):raise TutorError("Neplatný požadavek.")
        if action in {"transcribe","speak"} or (action in {"chat","answer"} and self.teacher.available()) or (action=="chat" and data.get("lesson_id") is None):
            return self._live_action(action,data)
        common = {"request_id", "confirmed"}
        allowed = {"start": common | {"topic"}, "answer": common | {"lesson_id", "revision", "answer"},
                   "next": common | {"lesson_id", "revision"}, "hint": common | {"lesson_id", "revision"},
                   "chat": common | {"lesson_id", "revision", "text"},
                   "abandon":common|{"lesson_id","revision"},
                   "switch":common|{"lesson_id","revision","topic"},
                   "start_proposal":common|{"lesson_id","revision","proposal_id"}}
        if action in {'start','switch'} and data.get('topic')=='verbs':
            allowed[action] |= {'verb','tense'}
        if action=="answer" and 'mode' in data:
            if data.get('mode')!='writing' or data.get('transcription_id') is not None:raise TutorError('Pro hlasové hodnocení je potřeba aktivní Terra.')
            allowed['answer']|={'mode','transcription_id'}
        if action not in allowed or not isinstance(data, dict) or set(data) != allowed[action] or data["confirmed"] is not True:
            raise TutorError("Neplatná nebo nepotvrzená akce. Rozpracovaný text zachovej.")
        request_id = identifier(data["request_id"])
        if action in {"start","switch"}:
            if action=="switch":
                if data["lesson_id"] is not None:identifier(data["lesson_id"])
                if type(data["revision"]) is not int:raise TutorError('Neplatná revize.')
            if data.get('topic')=='verbs':
                self.lesson_options.lesson(data['verb'],data['tense'])
            else:
                if not isinstance(data["topic"], str) or data["topic"] not in TOPICS:
                    raise TutorError("Vyber připravenou látku nebo si připrav návrh s Terrou.")
                if not exercises(self.items, data["topic"]):
                    raise TutorError("Látka nemá odpovídající kartičky ve slovníku.")
        else:
            if action!='start_proposal' or data['lesson_id'] is not None:identifier(data["lesson_id"])
            if type(data["revision"]) is not int or data["revision"] < 0:
                raise TutorError("Neplatná verze lekce.")
            field = "answer" if action == "answer" else "text" if action == "chat" else None
            if field and (not isinstance(data[field], str) or not data[field].strip() or len(data[field]) > 2000):
                raise TutorError("Napiš text o délce 1 až 2000 znaků.")
        digest = hashlib.sha256(encode({"action": action, "data": data}).encode()).hexdigest()
        with self._connect(write=True) as con:
            if con.execute("SELECT 1 FROM effects WHERE id=?",(request_id,)).fetchone():raise TutorConflict("ID už patří jiné akci.")
            previous = con.execute("SELECT * FROM operations WHERE id=?", (request_id,)).fetchone()
            if previous:
                if previous["digest"] != digest:
                    raise TutorConflict("Toto ID už patří jiné akci. Nic nebylo znovu odesláno.")
                return self._state(con)
            now = self.clock()
            if action in {"start","switch","start_proposal"}:
                latest = con.execute("SELECT * FROM lessons WHERE learner=? ORDER BY created DESC,rowid DESC LIMIT 1", (LEARNER,)).fetchone()
                if action in {"switch","start_proposal"}:
                    if (latest and (latest['id']!=data['lesson_id'] or latest['revision']!=data['revision'])) or (not latest and (data['lesson_id'] is not None or data['revision']!=0)):
                        raise TutorConflict('Téma se mezitím změnilo. Obnov stav.')
                    if latest and not self._closed(latest):
                        con.execute("UPDATE lessons SET status='abandoned',revision=revision+1,updated=? WHERE id=?",(now,latest['id']))
                elif latest and not self._closed(latest):
                    raise TutorConflict("Téma je rozehrané; můžeš ho kdykoli ukončit nebo vědomě změnit.")
                topic=data.get('topic','custom')
                chosen_title=chosen_grammar=None
                if topic=='verbs':
                    chosen_title,chosen_grammar,candidates=self.lesson_options.lesson(data['verb'],data['tense'])
                else:
                    candidates = exercises(self.items, topic) if topic!='custom' else []
                progress = {r["skill"]: r for r in con.execute("SELECT * FROM progress")}
                def rank(ex):
                    known=[progress[k] for k in (ex["key"]+":writing",ex["key"]+":spoken") if k in progress]
                    p = min(known,key=lambda r:r["due"]) if known else None
                    return (0 if p and p["due"] <= now else 1 if not p else 2, p["due"] if p else 0, ex["key"])
                candidates.sort(key=rank)
                chosen = candidates[:10]
                snapshot = {"curriculum": CURRICULUM_VERSION, "catalog_revision": self.catalog_revision,
                            "exercises": {ex["key"]: ex for ex in chosen}}
                if topic=='verbs':
                    snapshot.update(title=chosen_title,grammar=chosen_grammar,selection={'verb':data['verb'],'tense':data['tense']},conjugation_revision=self.lesson_options.revision)
                queue=[ex["key"] for ex in chosen]
                if action=='start_proposal':snapshot,queue=self._proposal(con,data['proposal_id'])
                con.execute("INSERT INTO lessons (id,learner,topic,revision,position,snapshot,queue,hinted,created,updated) VALUES (?,?,?,?,?,?,?,?,?,?)", (request_id, LEARNER, topic, 0, 0, encode(snapshot), encode(queue), 0, now, now))
                lesson_id = request_id
                con.execute("INSERT INTO messages VALUES (?,?,?,?)", (lesson_id, "guide", "Začneme: " + snapshot.get("title",TOPICS.get(topic,topic)) + ". Odpověď piš na prostřední tabuli. Dotazy sem se nehodnotí.", now))
            else:
                lesson_id = data["lesson_id"]
                row = self._lesson(con, lesson_id)
                latest = self._lesson(con)
                if latest["id"] != lesson_id or (row["revision"] != data["revision"] and not (action=='abandon' and data['revision']<=row['revision'])):
                    raise TutorConflict("Lekce se mezitím změnila. Obnov stav; rozpracovaný text zůstává.")
                queue, snapshot, pos = json.loads(row["queue"]), json.loads(row["snapshot"]), row["position"]
                ex = snapshot["exercises"][queue[pos]] if not self._closed(row) else None
                attempt = con.execute("SELECT 1 FROM attempts WHERE lesson=? AND position=?", (lesson_id, pos)).fetchone()
                if action=='abandon':
                    con.execute("UPDATE lessons SET status='abandoned' WHERE id=?",(lesson_id,))
                elif action == "answer":
                    if ex is None or attempt:
                        raise TutorConflict("Tato odpověď už byla vyhodnocena nebo je lekce dokončená.")
                    matched = normalize(data["answer"]) in {normalize(a) for a in ex["answers"]}
                    verdict = "correct" if matched else "check" if row["topic"] in {"vocabulary", "sentences", "custom"} else "incorrect"
                    evaluation = {"verdict": verdict, "expected": ex["answers"][0], "helped": bool(row["hinted"]),
                                  "message": "Správně" + (" s nápovědou." if row["hinted"] else " bez nápovědy.") if matched else "Odpověď se liší od kartičky; zkontroluj ji." if verdict == "check" else "Tento tvar se pro danou osobu nehodí.",
                                  "explanation": ex["explanation"], "mode": "writing"}
                    con.execute("INSERT INTO attempts VALUES (?,?,?,?,?,?)", (lesson_id, pos, request_id, data["answer"], encode(evaluation), now))
                    self._record_progress(con, ex, verdict, bool(row["hinted"]), now)
                    if not matched and len(queue) < 20:
                        queue.insert(min(pos + 3, len(queue)), queue[pos])
                        con.execute("UPDATE lessons SET queue=? WHERE id=?", (encode(queue), lesson_id))
                elif action == "next":
                    if ex is None or not attempt:
                        raise TutorConflict("Nejdřív odešli odpověď na aktuální zadání.")
                    con.execute("UPDATE lessons SET position=position+1,hinted=0 WHERE id=?", (lesson_id,))
                elif action == "hint":
                    if ex is None:
                        raise TutorConflict("Lekce je dokončená.")
                    con.execute("UPDATE lessons SET hinted=1 WHERE id=?", (lesson_id,))
                elif action == "chat":
                    con.execute("INSERT INTO messages VALUES (?,?,?,?)", (lesson_id, "user", data["text"], now))
                    reply = "Text je uložený jako dotaz, ne jako odpověď. V první fázi mohu nabídnout nápovědu a gramatiku tlačítkem vpravo. Živá Terra pro volné vysvětlení bude připojena v další fázi."
                    if any(term in normalize(data["text"]) for term in ("program", "vyvíj", "vyvoj", "vývoj", "terminál", "git ", "nasad")):
                        reply = "Tento učitel slouží pouze k výuce francouzštiny. Nemá nástroje pro vývoj, terminál, Git ani nasazení. Dotaz se nehodnotí jako jazyková odpověď."
                    con.execute("INSERT INTO messages VALUES (?,?,?,?)", (lesson_id, "guide", reply, now))
                con.execute("UPDATE lessons SET revision=revision+1,updated=? WHERE id=?", (now, lesson_id))
            row = self._lesson(con, lesson_id)
            con.execute("INSERT INTO operations VALUES (?,?,?,?)", (request_id, digest, lesson_id, row["revision"]))
            return self._state(con, row)

    def _record_progress(self, con, ex, verdict, helped, now, mode="writing"):
        matched = verdict == "correct"
        if ex.get('label'):
            con.execute('INSERT OR REPLACE INTO skill_labels VALUES (?,?)',(ex['key']+':'+mode,ex['label']))
        interval = 3 * 86400 if matched and not helped else 86400 if matched else 0
        con.execute("INSERT INTO progress VALUES (?,?,?,?,?,?,?,?) ON CONFLICT(skill) DO UPDATE SET attempts=attempts+1, independent=independent+excluded.independent, helped=helped+excluded.helped, misses=misses+excluded.misses, checks=checks+excluded.checks, due=excluded.due,last_seen=excluded.last_seen",
                    (ex["key"] + ":" + mode, 1, int(matched and not helped), int(matched and helped), int(verdict == "incorrect"), int(verdict == "check"), now + interval, now))

    def _audio_path(self, uid):
        item = next((i for i in self.items if i["uid"] == uid), None)
        entry = self.audio.get("items", {}).get(uid, {})
        if item is None or entry.get("sourceFr") != item["fr"]:
            return None
        relative = entry.get("fr", "")
        if not re.fullmatch(r"assets/vocabulary-fr-audio/[a-z0-9-]+/[a-f0-9]{64}\.mp3", relative):
            return None
        path = self.assets_root / relative
        if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(self.assets_root.resolve()):
            return None
        return path

    def audio_bytes(self, uid):
        path = self._audio_path(uid)
        if path is None:
            raise TutorError("Nahrávka slovíčka není dostupná.")
        raw = path.read_bytes()
        relative = path.relative_to(self.assets_root).as_posix()
        if hashlib.sha256(raw).hexdigest() != self.audio.get("assetSha256", {}).get(relative):
            raise TutorError("Nahrávka neodpovídá ověřenému slovníku.")
        return raw
