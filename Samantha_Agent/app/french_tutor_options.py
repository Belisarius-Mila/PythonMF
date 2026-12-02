"""Read-only lesson choices from Jana's vocabulary and maintained verb table.

Missing paradigms are planned explicitly with the teacher, never guessed.
The original two foundation topics remain readable for existing lessons.
"""
import csv
import hashlib
from pathlib import Path

from app.french_tutor_curriculum import PERSONS, normalize
from app.french_tutor_protocol import TutorError

TENSES = {
    'present': 'Přítomný čas · présent',
    'passe_compose': 'Minulý čas · passé composé',
    'imperfect': 'Minulý čas · imparfait',
    'future': 'Budoucí čas · futur simple',
    'futur_proche': 'Blízká budoucnost · futur proche',
    'plus_que_parfait': 'Předminulý čas · plus-que-parfait',
    'conditionnel': 'Podmiňovací způsob · conditionnel présent',
    'subjonctif': 'Spojovací způsob · subjonctif présent',
    'imperatif': 'Rozkazovací způsob · impératif',
}
THEMES = {
    'verbs': 'Slovesa · výběr slovesa a času',
    'vocabulary': 'Slovíčka Jany',
    'sentences': 'Věty a překlady',
    'prepositions': 'Předložky',
    'conjunctions': 'Spojky a souvětí',
    'numerals': 'Číslovky',
    'custom': 'Další téma podle domluvy s Terrou',
}
ALIASES = {
    "je m'appelle": "s'appeler", "elle s'appelle": "s'appeler", "tu t'appelles": "s'appeler",
    'je viens': 'venir', 'je voudrais': 'vouloir', "j'ai": 'avoir', 'tu as': 'avoir',
    'il habite': 'habiter', 'je suis': 'être', 'tu es': 'être', 'il est / elle est': 'être',
    'suis': 'être', "c'est": 'être', 'travaille': 'travailler', 'adore': 'adorer',
    'il y a': 'avoir', 'je ne sais pas': 'savoir', 'oublié': 'oublier', 'besoin de': 'avoir besoin de',
}
COLUMNS = {
    'present': ('Ind1','Ind2','Ind3','IndP1','IndP2','IndP3'),
    'future': ('FS1','FS2','FS3','FSP1','FSP2','FSP3'),
    'imperfect': ('Imp1','Imp2','Imp3','ImpP1','ImpP2','ImpP3'),
}
PREFIXES = (("je ","j'","j’"),('tu ',),('il/elle ','il / elle ','il ','elle ','on '),
            ('nous ',),('vous ',),('ils/elles ','ils / elles ','ils ','elles '))


class LessonOptions:
    def __init__(self, items, path=None):
        path = Path(path) if path is not None else Path(__file__).resolve().parents[2] / 'VocabularyFR/VerbeFR.csv'
        self.revision = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
        self.verbs = {}
        if path.is_file():
            with path.open(encoding='utf-8-sig',newline='') as source:
                for row in csv.DictReader(source):
                    infinitive = normalize(row.get('InfFR',''))
                    if not infinitive:
                        continue
                    if infinitive in self.verbs:
                        raise TutorError('Tabulka sloves má duplicitní infinitiv.')
                    self.verbs[infinitive] = {'id':infinitive,'fr':row['InfFR'].strip(),'cz':row.get('InfCZ','').strip(),'source_uids':[], 'paradigms':{}}
                    for tense, columns in COLUMNS.items():
                        forms=[]
                        for index,column in enumerate(columns):
                            raw=(row.get(column) or '').strip()
                            prefix=next((prefix for prefix in PREFIXES[index] if raw.casefold().startswith(prefix)),None)
                            if prefix:
                                form=raw[len(prefix):].strip()
                                if form and '…' not in form and '...' not in form:
                                    forms.append({'person':('j’' if prefix in {"j'",'j’'} else PERSONS[index]) if infinitive!='falloir' else 'il', 'form':form,'example':raw})
                        if len(forms)==6 or (infinitive=='falloir' and len(forms)==1):
                            self.verbs[infinitive]['paradigms'][tense]=forms
        for item in items:
            raw=normalize(item['fr'])
            if 'verb' not in item.get('partOfSpeech',[]) and raw not in self.verbs and raw not in {'parler','aller'}:
                continue
            infinitive=normalize(item.get('lemma') or ALIASES.get(raw,raw))
            record=self.verbs.setdefault(infinitive, {'id':infinitive,'fr':infinitive,'cz':item['cz'],'source_uids':[], 'paradigms':{}})
            record['source_uids'].append(item['uid'])
        self.verbs=dict(sorted(self.verbs.items()))

    def public(self):
        return [{'id':v['id'],'fr':v['fr'],'cz':v['cz'],'source_uids':v['source_uids'],
                 'local_tenses':list(v['paradigms'])} for v in self.verbs.values()]

    def selected(self, verb, tense):
        if not isinstance(verb,str) or verb not in self.verbs or not isinstance(tense,str) or tense not in TENSES:
            raise TutorError('Vyber sloveso ze slovní zásoby a platný čas.')
        return self.verbs[verb],TENSES[tense]

    def lesson(self, verb, tense):
        record,title=self.selected(verb,tense)
        forms=record['paradigms'].get(tense)
        if not forms:
            raise TutorError('Pro toto sloveso a čas nejprve připrav návrh s Terrou. Nic se neodeslalo automaticky.')
        label=record['fr']+' · '+title
        exercises=[]
        for index,row in enumerate(forms):
            form=row['form']
            alternatives=[value.strip() for value in form.split('/') if value.strip()]
            exercises.append({'key':f'verb:{verb}:{tense}:{index}', 'uid':next(iter(record['source_uids']),''),
                'topic':'verbs','prompt':f"{row['person']} … ({record['fr']})",'prompt_language':'fr',
                'instruction':'Doplň pouze tvar slovesa. '+title+'.','answers':alternatives,'hint':form,
                'label':label+' · '+row['person'],'explanation':'Tvar spoj se správnou osobou a vybraným časem.'})
        grammar={'title':label,'rule':'Procvičujeme sloveso '+record['fr']+' ve zvoleném čase. Všímej si jednotlivých osob.',
                 'example':forms[0]['example'],'forms':[{'person':f['person'],'form':f['form']} for f in forms]}
        return label,grammar,exercises
