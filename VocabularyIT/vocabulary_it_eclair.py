"""Build and preview La Frase éclair using existing, exact IT/CZ recordings.

The private bundle is reproducible from reviewed source identities. No network,
synthesis, deployment, or writes to the original vocabulary or French rooms.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Samantha_Agent"))
from app.vocabulary_fr_multiplayer import EclairCatalog, GameError, GameServer, Handler, Rooms

SOURCE = Path(__file__).with_suffix(".json")
DEFAULT_BUNDLE = ROOT / "Samantha_Agent/data/private/vocabulary-it-eclair/prepared-v2"


class ItalianEclairCatalog(EclairCatalog):
    PRONOUNS = ("io", "tu", "lui", "lei", "noi", "voi", "loro")
    PRONOUN_GROUPS = (("io",), ("tu",), ("lui", "lei"), ("noi",), ("voi",), ("loro",))
    ROUND_ID = r"it-pe-[0-9]{4}"
    KIND = "la-frase-eclair"
    SENTENCE = "sentenceIt"
    VARIANT = "variantIt"


class ItalianCatalog:
    """Only La Frase éclair uses this service; classroom games stay local."""
    def __init__(self, docs=ROOT / "docs"):
        self.docs = Path(docs).resolve()
        blob = (self.docs / "data/vocabulary-it-v2.json").read_bytes()
        data = json.loads(blob)
        if data.get("language") != "it" or data.get("schemaVersion") != 2:
            raise ValueError("Invalid Italian vocabulary")
        self.revision = hashlib.sha256(blob).hexdigest()
        audio = json.loads((self.docs / "data/vocabulary-it-audio.json").read_text())
        first = next(iter(audio["items"].values()))
        # A word sample unlocks audio in the user's initial gesture, exactly
        # as in French, without revealing a future sentence answer.
        self.items = {"sample": {"audio": first["it"]}}


class ItalianRooms(Rooms):
    def create(self, payload):
        if payload.get("mode") != "eclair":
            raise GameError("Tato služba nabízí La Frase éclair.")
        return super().create(payload)


class ItalianHandler(Handler):
    API = "/api/vocabulary-it/rooms"
    INDEX = "/vocabulary-it/"
    GAMES = ()
    STATIC_PREFIXES = ("/vocabulary-it/", "/assets/vocabulary-it-v2/", "/assets/vocabulary-it-audio/", "/assets/vocabulary-it-sentences/")
    STATIC_FILES = frozenset("/data/" + name for name in (
        "vocabulary-it-v2.json", "vocabulary-it-audio.json", "vocabulary-it-quiz.json",
        "vocabulary-it-sentence-audio.json", "vocabulary-it-sentence-pictures.json"))


def load_bundle(directory=DEFAULT_BUNDLE):
    directory = Path(directory)
    return ItalianEclairCatalog(directory, prompt_audio=directory / "prompt-audio")


def build(output, *, docs=ROOT / "docs", source=SOURCE):
    """Fail closed on changed editorial sentences, image spans or recordings."""
    docs, output = Path(docs).resolve(), Path(output)
    if output.exists() or output.is_symlink() or output.resolve().is_relative_to(docs):
        raise ValueError("Use a new private directory outside docs")
    editorial = json.loads(Path(source).read_text())
    if editorial.get("language") != "it" or editorial.get("schemaVersion") != 1:
        raise ValueError("Invalid editorial source")
    data = json.loads((docs / "data/vocabulary-it-v2.json").read_text())
    items = {item["uid"]: item for item in data["items"]}
    audio = json.loads((docs / "data/vocabulary-it-sentence-audio.json").read_text())
    pictures = json.loads((docs / "data/vocabulary-it-sentence-pictures.json").read_text())
    if (audio.get("language") != "it" or audio.get("kind") != "sentences" or audio.get("status") != "complete"
            or audio.get("voices") != {"it": "it-IT-ElsaNeural", "cz": "cs-CZ-VlastaNeural"} or audio.get("rate") != "-10%"):
        raise ValueError("Unreviewed audio source")
    media, prompt_media, rounds, prompts = {}, {}, [], {}

    def asset(relative, expected, collection, prefixes):
        if not isinstance(relative, str) or not relative.startswith(prefixes) or ".." in Path(relative).parts:
            raise ValueError("Invalid source media reference")
        path = docs / relative
        if path.is_symlink() or not path.resolve().is_relative_to(docs) or path.suffix not in (".mp3", ".webp"):
            raise ValueError("Unsafe source media")
        body = path.read_bytes()
        digest = hashlib.sha256(body).hexdigest()
        if not re.fullmatch(r"[a-f0-9]{64}", expected or "") or digest != expected:
            raise ValueError("Source media changed")
        name = digest + path.suffix
        collection[name] = body
        return name

    seen = set()
    for entry in editorial["rounds"]:
        uid = entry["sourceUid"]
        if uid in seen:
            raise ValueError("Repeated source identity")
        seen.add(uid)
        item, sound = items[uid], audio["items"][uid]
        sentence, prompt = entry["sentenceIt"], entry["promptCs"]
        forms = editorial["verbs"][entry["infinitive"]]
        person = entry["person"]
        if (type(person) is not int or not 0 <= person < 6 or len(forms) != 6
                or sentence != item["sentenceIt"] or prompt != item["sentenceCz"]
                or sound.get("uid") != uid or sound.get("sourceIt") != item["it"] or sound.get("sourceCz") != item["cz"]
                or sound.get("sourceSentenceIt") != sentence or sound.get("spokenIt") != sentence
                or sound.get("sourceSentenceCz") != prompt or sound.get("spokenCz") != prompt
                or not item.get("active") or not item.get("imageReviewed")):
            raise ValueError("Editorial sentence/audio identity changed")
        # Drop an explicit subject only from the visible continuation, keeping
        # the complete original sentence and audio verbatim in the result.
        match = re.match(r"(?:(io|tu|lui|lei|noi|voi|loro) )?([^ ]+)(?: (.*))?$", sentence, re.I)
        if not match or match[2].lower() != forms[person] or (match[1] and match[1].lower() not in ItalianEclairCatalog.PRONOUN_GROUPS[person]):
            raise ValueError("Reviewed subject/conjugation mismatch")
        accepted = [match[1].lower()] if match[1] else list(ItalianEclairCatalog.PRONOUN_GROUPS[person])
        remainder = match[3] or ""
        picture = pictures["entries"].get(uid, {})
        if (picture.get("sourceSentenceIt") != sentence or picture.get("sourceSentenceCz") != prompt
                or picture.get("reviewed") is not True):
            raise ValueError("Changed sentence picture review")
        offset = len(sentence) - len(remainder)
        hint = {"text": entry["infinitive"], "role": "hint_only"}
        verb_image = next((i["image"] for i in items.values()
                           if i["it"] in (entry["infinitive"], *forms) and i.get("imageReviewed")), None)
        if verb_image:
            hint["image"] = asset(verb_image, Path(verb_image).stem, media, ("assets/vocabulary-it-v2/",))
        segments, cursor = [hint], 0
        for concept in sorted(picture.get("concepts", []), key=lambda c: c["start"]):
            start, end = concept["start"] - offset, concept["end"] - offset
            if start < 0:
                continue
            if not 0 <= cursor <= start < end <= len(remainder) or remainder[start:end] != concept["text"]:
                raise ValueError(f"Invalid image span: {uid} {concept['text']!r}")
            illustrated = items[concept["uid"]]
            if (concept.get("sourceIt") != illustrated["it"] or concept.get("sourceCz") != illustrated["cz"]
                    or not illustrated.get("imageReviewed")):
                raise ValueError("Image meaning changed")
            if start > cursor:
                segments.append({"text": remainder[cursor:start]})
            relative = illustrated["image"]
            segments.append({"text": concept["text"], "image": asset(relative, Path(relative).stem, media, ("assets/vocabulary-it-v2/",))})
            cursor = end
        if cursor < len(remainder):
            segments.append({"text": remainder[cursor:]})
        if not segments:
            raise ValueError("Missing sentence continuation")
        round_id = "it-pe-" + uid.removeprefix("vit-")
        it_audio = asset(sound["it"], audio["assetSha256"].get(sound["it"]), media, ("assets/vocabulary-it-sentences/",))
        cs_audio = asset(sound["cz"], audio["assetSha256"].get(sound["cz"]), prompt_media, ("assets/vocabulary-it-sentences/",))
        prompts[round_id] = {"promptCs": prompt, "spokenCs": prompt, "audio": cs_audio, "duration": entry["promptDuration"]}
        rounds.append({"id": round_id, "sourceUid": uid, "infinitive": entry["infinitive"], "promptCs": prompt,
                       "sentenceIt": sentence, "canonicalPronoun": accepted[0], "acceptedPronouns": accepted,
                       "acceptedVerb": forms[person], "verbForms": forms, "variants": {p: sentence for p in accepted},
                       "segments": segments, "audio": it_audio})
    if len(rounds) < 50 or {e["person"] for e in editorial["rounds"]} != set(range(6)):
        raise ValueError("At least 50 reviewed rounds and all six persons are required")
    blob = json.dumps({"schemaVersion": 1, "kind": "la-frase-eclair-runtime-v1", "rounds": rounds}, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    manifest = {"kind": "la-frase-eclair-private-bundle-v1", "roundCount": len(rounds),
                "files": {"rounds.json": hashlib.sha256(blob).hexdigest(), **{"media/" + n: n.split(".")[0] for n in sorted(media)}}}
    sealed = (json.dumps(manifest, indent=2) + "\n").encode()
    prompt_manifest = {"schemaVersion": 1, "kind": "la-frase-eclair-czech-audio-v1",
                       "catalogRevision": hashlib.sha256(blob + b"\0" + sealed).hexdigest(),
                       "voice": "cs-CZ-VlastaNeural", "rate": "-10%", "records": prompts,
                       "files": {"media/" + n: n.split(".")[0] for n in sorted(prompt_media)}}
    # Validate every input before creating any output. Existing bundles are
    # never overwritten; assets remain private under opaque content hashes.
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    for directory, assets in ((output, media), (output / "prompt-audio", prompt_media)):
        (directory / "media").mkdir(mode=0o700, parents=True)
        for name, body in assets.items():
            (directory / "media" / name).write_bytes(body)
    (output / "rounds.json").write_bytes(blob)
    (output / "manifest.json").write_bytes(sealed)
    (output / "prompt-audio/manifest.json").write_text(json.dumps(prompt_manifest, ensure_ascii=False, indent=2) + "\n")
    for path in output.rglob("*"):
        if path.is_file():
            path.chmod(0o600)
    load_bundle(output)
    return {"roundCount": len(rounds), "verbCount": len({r["infinitive"] for r in rounds}),
            "resultAudio": len({r["audio"] for r in rounds}), "promptAudio": len(prompt_media), "mediaFiles": len(media) + len(prompt_media)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, help="Create a new private bundle, without starting a server")
    parser.add_argument("--bundle", type=Path, default=DEFAULT_BUNDLE)
    parser.add_argument("--port", type=int, default=8794)
    parser.add_argument("--public-origin", help="Separately approved HTTPS origin; the listener remains loopback-only")
    parser.add_argument("--database", type=Path, default=ROOT / "Samantha_Agent/data/private/vocabulary-it-eclair/preview-rooms.sqlite3")
    args = parser.parse_args()
    if args.build:
        print(json.dumps(build(args.build)))
        return
    rooms = ItalianRooms(args.database, ItalianCatalog(), eclair=load_bundle(args.bundle))
    server = GameServer(("127.0.0.1", args.port), rooms, args.public_origin, handler=ItalianHandler)
    print(f"La Frase éclair: {server.origin}/vocabulary-it/eclair.html?solo=1", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
