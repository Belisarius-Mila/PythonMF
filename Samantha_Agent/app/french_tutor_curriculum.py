"""Reviewed phase-one exercises; no generated answers or executable model output."""
from __future__ import annotations

import unicodedata

PERSONS = ("je", "tu", "il / elle", "nous", "vous", "ils / elles")
VERBS = {
    "parler": {
        "cz": "mluvit", "forms": ("parle", "parles", "parle", "parlons", "parlez", "parlent"),
        "rule": "Pravidelná slovesa na -er: odstraň -er a přidej -e, -es, -e, -ons, -ez, -ent.",
        "example": "Nous parlons français. — Mluvíme francouzsky.",
    },
    "aller": {
        "cz": "jít / jet", "forms": ("vais", "vas", "va", "allons", "allez", "vont"),
        "rule": "Aller je nepravidelné. Tvary vais, vas, va, allons, allez, vont se učíme společně s osobami.",
        "example": "Je vais à Paris. — Jedu do Paříže.",
    },
}
TOPICS = {"parler": "Parler v přítomném čase", "aller": "Aller v přítomném čase", "vocabulary": "Slovíčka Jany", "sentences": "Krátké věty"}


def normalize(text: str) -> str:
    """Keep accents and spelling; ignore casing, whitespace and final punctuation."""
    return " ".join(unicodedata.normalize("NFC", text).replace("’", "'").casefold().split()).rstrip(".!? ")


def exercises(items: list[dict], topic: str) -> list[dict]:
    if topic == "vocabulary":
        return [dict(key="word:" + i["uid"], uid=i["uid"], topic=topic,
                     prompt=i["cz"], instruction="Napiš francouzský výraz podle své kartičky.",
                     answers=[i["fr"]], hint=i["fr"], explanation="Porovnáváme se zněním kartičky. Jinou správnou variantu zatím neumí tento základ samostatně posoudit.")
                for i in items]
    if topic == "sentences":
        samples = (("parler", "Mluvíme francouzsky.", "Nous parlons français."),
                   ("parler", "Mluvíš francouzsky.", "Tu parles français."),
                   ("parler", "Mluvíte francouzsky.", "Vous parlez français."),
                   ("aller", "Jedu do Paříže.", "Je vais à Paris."),
                   ("aller", "Jedeme do Paříže.", "Nous allons à Paris."),
                   ("aller", "Jedete do Paříže.", "Vous allez à Paris."))
        sources = {i["fr"]: i["uid"] for i in items}
        return [dict(key=f"sentence:{n}", uid=sources[verb], topic=topic, prompt=cz,
                     instruction="Přelož krátkou větu do francouzštiny.", answers=[fr], hint=fr,
                     explanation="Procvičujeme konkrétní vzor s aller nebo parler. Jinou formulaci je potřeba zkontrolovat; základ ji neposuzuje jako prokázanou chybu.")
                for n, (verb, cz, fr) in enumerate(samples) if verb in sources]
    verb = VERBS[topic]
    source = next((i for i in items if normalize(i["fr"]) == topic), None)
    if source is None:
        return []
    return [dict(key=f"present:{topic}:{n}", uid=source["uid"], topic=topic,
                 prompt=f"{person} … ({topic})", instruction="Doplň pouze tvar slovesa v přítomném čase.",
                 answers=[form], hint=form, explanation=verb["rule"])
            for n, (person, form) in enumerate(zip(PERSONS, verb["forms"]))]


def grammar(topic: str) -> dict:
    if topic == "vocabulary":
        return {"title": "Slovíčka z Francouzštiny Jana", "rule": "Odpovídej francouzsky. Diakritika zůstává součástí psané odpovědi. Neshoda s kartičkou znamená, že je potřeba odpověď zkontrolovat; není to důkaz, že je chybná.", "example": "Nápověda se zaznamená zvlášť. Výsledek bez pomoci má pro opakování větší váhu.", "forms": []}
    if topic == "sentences":
        return {"title": "Krátké věty", "rule": "Ve větě potřebujeme osobní zájmeno a odpovídající tvar slovesa. À Paris znamená v Paříži nebo do Paříže podle slovesa.", "example": "Nous parlons français. — Mluvíme francouzsky. Je vais à Paris. — Jedu do Paříže.", "forms": []}
    verb = VERBS[topic]
    return {"title": topic + " — " + verb["cz"], "rule": verb["rule"], "example": verb["example"],
            "forms": [{"person": person, "form": form} for person, form in zip(PERSONS, verb["forms"])]}


def skill_label(skill: str, items: list[dict]) -> str:
    key = skill.removesuffix(":writing")
    if key.startswith("word:"):
        uid = key.removeprefix("word:")
        item = next((i for i in items if i["uid"] == uid), None)
        return item["fr"] + " — " + item["cz"] if item else "Starší slovíčko"
    if key.startswith("present:"):
        parts = key.split(":")
        if len(parts) == 3 and parts[1] in VERBS and parts[2] in {str(n) for n in range(6)}:
            return parts[1] + " · " + PERSONS[int(parts[2])]
    if key.startswith("sentence:"):
        ex = next((e for e in exercises(items, "sentences") if e["key"] == key), None)
        if ex:
            return ex["prompt"]
    return "Starší látka k opakování"
