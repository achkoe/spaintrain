import requests
from types import SimpleNamespace
import json
import pathlib

qmap_normal = {
    'infinitive': dict(key='infinitive', position=0),  # poner
    'first-person, present, singular': dict(key='present', position=0),    # pongo
    'first-person, indicative, present, singular': dict(key='present', position=0),  # pongo
    'indicative, informal, present, second-person, singular': dict(key='present', position=1),   # pones
    'indicative, present, singular, third-person': dict(key='present', position=2),  # pone
    'first-person, indicative, plural, present': dict(key='present', position=3),    # ponemos
    'indicative, plural, present, second-person': dict(key='present', position=4),   # ponéis
    'indicative, plural, present, third-person': dict(key='present', position=5),    # ponen

    'first-person, imperfect, indicative, singular': dict(key='imperfect', position=0),   # ponía
    'imperfect, indicative, second-person, singular': dict(key='imperfect', position=1),  # ponías
    'imperfect, indicative, singular, third-person': dict(key='imperfect', position=2),   # ponía
    'first-person, imperfect, indicative, plural': dict(key='imperfect', position=3),     # poníamos
    'imperfect, indicative, plural, second-person': dict(key='imperfect', position=4),    # poníais
    'imperfect, indicative, plural, third-person': dict(key='imperfect', position=5),     # ponían

    'first-person, indicative, preterite, singular': dict(key='preterite', position=0),  # puse
    'first-person, preterite, singular': dict(key='preterite', position=0),  # puse
    'indicative, preterite, second-person, singular': dict(key='preterite', position=1),     # pusiste
    'indicative, preterite, singular, third-person': dict(key='preterite', position=2),  # puso
    'first-person, indicative, plural, preterite': dict(key='preterite', position=3),    # pusimos
    'indicative, plural, preterite, second-person': dict(key='preterite', position=4),   # pusisteis
    'indicative, plural, preterite, third-person': dict(key='preterite', position=5),    # pusieron

    'participle, past': dict(key='participle', position=0),  # puesto
    'gerund': dict(key='gerund', position=0),    # poniendo

    'first-person, future, indicative, singular': dict(key='future', position=0) ,    # pondré
    'future, indicative, second-person, singular': dict(key='future', position=1),    # pondrás
    'future, indicative, singular, third-person': dict(key='future', position=2),     # pondrá
    'first-person, future, indicative, plural': dict(key='future', position=3),   # pondremos
    'future, indicative, plural, second-person': dict(key='future', position=4),  # pondréis
    'future, indicative, plural, third-person': dict(key='future', position=5),   # pondrán

    'conditional, first-person, indicative, singular': dict(key='conditional', position=0),  # pondría
    'conditional, indicative, second-person, singular': dict(key='conditional', position=1),     # pondrías
    'conditional, indicative, singular, third-person': dict(key='conditional', position=2),  # pondría
    'conditional, first-person, indicative, plural': dict(key='conditional', position=3),    # pondríamos
    'conditional, indicative, plural, second-person': dict(key='conditional', position=4),   # pondríais
    'conditional, indicative, plural, third-person': dict(key='conditional', position=5),    # pondrían

    'first-person, present, singular, subjunctive': dict(key='subjunctive_present', position=0),     # ponga
    'informal, present, second-person, singular, subjunctive': dict(key='subjunctive_present', position=1),  # pongas
    'present, singular, subjunctive, third-person': dict(key='subjunctive_present', position=2),     # ponga
    'first-person, plural, present, subjunctive': dict(key='subjunctive_present', position=3),   # pongamos
    'plural, present, second-person, subjunctive': dict(key='subjunctive_present', position=4),  # pongáis
    'plural, present, subjunctive, third-person': dict(key='subjunctive_present', position=5),   # pongan

    'first-person, imperfect, singular, subjunctive': dict(key='subjunctive_imperfect_ra', position=0),     # pusiera
    'imperfect, second-person, singular, subjunctive': dict(key='subjunctive_imperfect_ra', position=1),    # pusieras
    'imperfect, singular, subjunctive, third-person': dict(key='subjunctive_imperfect_ra', position=2),     # pusiera
    'first-person, imperfect, plural, subjunctive': dict(key='subjunctive_imperfect_ra', position=3),   # pusiéramos
    'imperfect, plural, second-person, subjunctive': dict(key='subjunctive_imperfect_ra', position=4),  # pusierais
    'imperfect, plural, subjunctive, third-person': dict(key='subjunctive_imperfect_ra', position=5),   # pusieran
    'first-person, imperfect, imperfect-se, singular, subjunctive': dict(key='subjunctive_imperfect_se', position=0),   # pusiese
    'imperfect, imperfect-se, second-person, singular, subjunctive': dict(key='subjunctive_imperfect_se', position=1),  # pusieses
    'imperfect, imperfect-se, singular, subjunctive, third-person': dict(key='subjunctive_imperfect_se', position=2),   # pusiese
    'first-person, imperfect, imperfect-se, plural, subjunctive': dict(key='subjunctive_imperfect_se', position=3),     # pusiésemos
    'imperfect, imperfect-se, plural, second-person, subjunctive': dict(key='subjunctive_imperfect_se', position=4),    # pusieseis
    'imperfect, imperfect-se, plural, subjunctive, third-person': dict(key='subjunctive_imperfect_se', position=5),     # pusiesen

    'imperative, informal, second-person, singular': dict(key='imperative', position=1),     # pon
    'formal, imperative, second-person-semantically, singular, third-person': dict(key='imperative', position=2),    # ponga
    'imperative, singular, third-person': dict(key='imperative', position=2),    # ponga
    'first-person, imperative, plural': dict(key='imperative', position=3),  # pongamos
    'imperative, plural, second-person': dict(key='imperative', position=4),     # poned
    'formal, imperative, plural, second-person-semantically, third-person': dict(key='imperative', position=5),  # pongan
    'imperative, plural, third-person': dict(key='imperative', position=5),  # pongan
}
qmap_reflexive = {
    'infinitive': dict(key='infinitive', position=0),   # ponerse
    # 'gerund': dict(key='gerund', position=0),   # poniéndose

    'first-person, gerund, singular': dict(key='gerund', position=0),   # poniéndome
    'gerund, second-person, singular': dict(key='gerund', position=1),  # poniéndote
    'gerund, singular, third-person': dict(key='gerund', position=2),   # poniéndose
    'first-person, gerund, plural': dict(key='gerund', position=3),     # poniéndonos
    'gerund, plural, second-person': dict(key='gerund', position=4),    # poniéndoos
    'gerund, plural, third-person': dict(key='gerund', position=5),     # poniéndose

    'first-person, indicative, present, singular': dict(key='present', position=0),     # me pongo
    'indicative, informal, present, second-person, singular': dict(key='present', position=1),  # te pones
    'indicative, present, singular, third-person': dict(key='present', position=2),     # se pone
    'first-person, indicative, plural, present': dict(key='present', position=3),   # nos ponemos
    'indicative, plural, present, second-person': dict(key='present', position=4),  # os ponéis
    'indicative, plural, present, third-person': dict(key='present', position=5),   # se ponen

    'first-person, imperfect, indicative, singular': dict(key='imperfect', position=0),     # me ponía
    'imperfect, indicative, second-person, singular': dict(key='imperfect', position=1),    # te ponías
    'imperfect, indicative, singular, third-person': dict(key='imperfect', position=2),     # se ponía
    'first-person, imperfect, indicative, plural': dict(key='imperfect', position=3),   # nos poníamos
    'imperfect, indicative, plural, second-person': dict(key='imperfect', position=4),  # os poníais
    'imperfect, indicative, plural, third-person': dict(key='imperfect', position=5),   # se ponían

    'first-person, indicative, preterite, singular': dict(key='preterite', position=0),   # me puse
    'indicative, preterite, second-person, singular': dict(key='preterite', position=1),  # te pusiste
    'indicative, preterite, singular, third-person': dict(key='preterite', position=2),   # se puso
    'first-person, indicative, plural, preterite': dict(key='preterite', position=3),     # nos pusimos
    'indicative, plural, preterite, second-person': dict(key='preterite', position=4),    # os pusisteis
    'indicative, plural, preterite, third-person': dict(key='preterite', position=5),     # se pusieron

    'first-person, future, indicative, singular': dict(key='future', position=0),    # me pondré
    'future, indicative, second-person, singular': dict(key='future', position=1),   # te pondrás
    'future, indicative, singular, third-person': dict(key='future', position=2),    # se pondrá
    'first-person, future, indicative, plural': dict(key='future', position=3),  # nos pondremos
    'future, indicative, plural, second-person': dict(key='future', position=4),     # os pondréis
    'future, indicative, plural, third-person': dict(key='future', position=5),  # se pondrán

    'conditional, first-person, indicative, singular': dict(key='conditional', position=0),  # me pondría
    'conditional, indicative, second-person, singular': dict(key='conditional', position=1),     # te pondrías
    'conditional, indicative, singular, third-person': dict(key='conditional', position=2),  # se pondría
    'conditional, first-person, indicative, plural': dict(key='conditional', position=3),    # nos pondríamos
    'conditional, indicative, plural, second-person': dict(key='conditional', position=4),   # os pondríais
    'conditional, indicative, plural, third-person': dict(key='conditional', position=5),    # se pondrían

    'first-person, present, singular, subjunctive': dict(key='subjunctive_present', position=0),    # me ponga
    'informal, present, second-person, singular, subjunctive': dict(key='subjunctive_present', position=1),     # te pongas
    'present, singular, subjunctive, third-person': dict(key='subjunctive_present', position=2),    # se ponga
    'first-person, plural, present, subjunctive': dict(key='subjunctive_present', position=3),  # nos pongamos
    'plural, present, second-person, subjunctive': dict(key='subjunctive_present', position=4),     # os pongáis
    'plural, present, subjunctive, third-person': dict(key='subjunctive_present', position=5),  # se pongan

    'first-person, imperfect, singular, subjunctive': dict(key='subjunctive_imperfect_ra', position=0),    # me pusiera
    'imperfect, second-person, singular, subjunctive': dict(key='subjunctive_imperfect_ra', position=1),   # te pusieras
    'imperfect, singular, subjunctive, third-person': dict(key='subjunctive_imperfect_ra', position=2),    # se pusiera
    'first-person, imperfect, plural, subjunctive': dict(key='subjunctive_imperfect_ra', position=3),  # nos pusiéramos
    'imperfect, plural, second-person, subjunctive': dict(key='subjunctive_imperfect_ra', position=4),     # os pusierais
    'imperfect, plural, subjunctive, third-person': dict(key='subjunctive_imperfect_ra', position=5),  # se pusieran
    'first-person, imperfect, imperfect-se, singular, subjunctive': dict(key='subjunctive_imperfect_se', position=0),  # me pusiese
    'imperfect, imperfect-se, second-person, singular, subjunctive': dict(key='subjunctive_imperfect_se', position=1),     # te pusieses
    'imperfect, imperfect-se, singular, subjunctive, third-person': dict(key='subjunctive_imperfect_se', position=2),  # se pusiese
    'first-person, imperfect, imperfect-se, plural, subjunctive': dict(key='subjunctive_imperfect_se', position=3),    # nos pusiésemos
    'imperfect, imperfect-se, plural, second-person, subjunctive': dict(key='subjunctive_imperfect_se', position=4),   # os pusieseis
    'imperfect, imperfect-se, plural, subjunctive, third-person': dict(key='subjunctive_imperfect_se', position=5),    # se pusiesen

    'imperative, informal, second-person, singular': dict(key='imperative', position=1),    # ponte
    'formal, imperative, second-person-semantically, singular, third-person': dict(key='imperative', position=2),   # póngase
    'imperative, singular, third-person': dict(key='imperative', position=2),   # póngase
    'first-person, imperative, plural': dict(key='imperative', position=3),     # pongámonos
    'imperative, plural, second-person': dict(key='imperative', position=4),    # poneos
    'formal, imperative, plural, second-person-semantically, third-person': dict(key='imperative', position=5),     # pónganse
    'imperative, plural, third-person': dict(key='imperative', position=5),     # pónganse
}

prefixes = ["yo", "tú", "él/ella/usted", "nosotros", "vosotros", "ellos/ellas/ustedes"]
time_map = {
    'present': 'Presente', 
    'imperfect': 'Preterito Imperfect', 
    'preterite': 'Preterito Indefinido', 
    'future': 'Futuro Simple', 
    'conditional': 'Conditional Simple', 
    'subjunctive_present': 'Presente de Subjunctivo',
    'imperative':  'Imperativo',
}
pg_map = {
    'participle': 'Participio',
    'gerund': 'Gerundio',
}


def get_spanish_to_german(word: str):
    url = f"https://freedictionaryapi.com/api/v1/entries/es/{word}"
    response = requests.get(url, params={"translations": "true"})
    print(f"free -> {response.status_code}")
    if response.status_code != 200:
        return None
    data = response.json()
    response.raise_for_status()
    with pathlib.Path("_free.json").open("w") as fp:
        print(json.dumps(data, indent=4), file=fp)

    word_map = dict(normal=dict(), reflexive=dict())

    positions = []
    for entry in data.get("entries", []):
            for index, form in enumerate(entry.get("forms", [])):
                if form.get('tags', []) == ['inflection-template']:
                    positions.append(index)

    # length of positions == 3 ==> reflexive

    for entry in data.get("entries", []):
        for searchstr, tmap in qmap_normal.items():
            for form in entry.get("forms", [])[:positions[1]]:
                tags = set(form.get("tags", []))
                word = form.get("word")
                searchset = set([item.strip() for item in searchstr.split(',')]) 
                if tags == searchset:
                    word_map['normal'].setdefault(tmap['key'], [None] * 6)
                    if word_map['normal'][tmap['key']][tmap['position']] is None:
                        word_map['normal'][tmap['key']][tmap['position']] = word
                    continue

        if len(positions) > 2:
            for searchstr, tmap in qmap_reflexive.items():
                for form in entry.get("forms", [])[positions[2]:]:
                    tags = set(form.get("tags", []))
                    word = form.get("word")
                    searchset = set([item.strip() for item in searchstr.split(',')]) 
                    if tags == searchset:
                        word_map['reflexive'].setdefault(tmap['key'], [None] * 6)
                        if word_map['reflexive'][tmap['key']][tmap['position']] is None:
                            word_map['reflexive'][tmap['key']][tmap['position']] = word
                        else:
                            word_map['reflexive'][tmap['key']][tmap['position']] = '{} ({})'.format(word_map['reflexive'][tmap['key']][tmap['position']], word)
                        continue
    with pathlib.Path('_conjugations.json').open("w") as fp:
        json.dump(word_map, fp, indent=4)

    rlist = []
    for section, conjugations in word_map.items():
        if len(conjugations) == 0:
            continue
        for key, timestr in time_map.items():
            question = "Konjugation des Verbs <b>{}</b> im {}?".format(conjugations['infinitive'][0], timestr)
            answer = []
            for item, prefix in zip(conjugations[key], prefixes):
                if item is None:
                    continue
                answer.append('{prefix} {item}'.format(prefix=prefix if section == "normal" else '', item=item).strip())
            rlist.append("{}|{}".format(question, '<br/>'.join(answer)))

        question = "Konjugation des Verbs <b>{}</b> im <b>{}</b>?".format(conjugations['infinitive'][0], 'Imperfecto de Subjunctivo')
        answer = []
        for key in ('subjunctive_imperfect_ra', 'subjunctive_imperfect_se'):
            for item, prefix in zip(conjugations[key], prefixes):
                answer.append('{prefix} {item}'.format(prefix=prefix if section == "normal" else '', item=item).strip())
            answer.append('')
        del answer[-1]
        rlist.append("{}|{}".format(question, '<br/>'.join(answer)))

        if section == 'normal':
            for key, timestr in pg_map.items():
                question = "Wie lautet das {} des Verbs <b>{}</b>?".format(timestr, conjugations['infinitive'][0])
                answer = conjugations[key][0]
                rlist.append("{}|{}".format(question, answer))

        else:
            question = "Wie lauten die Formen des {} für das Verbs <b>{}</b>?".format(pg_map['gerund'], conjugations['infinitive'][0])
            answer = []
            for item in conjugations['gerund']:
                answer.append(item)
            rlist.append("{}|{}".format(question, '<br/>'.join(answer)))




    for item in rlist:
        print(item)


def get_pons(word):
    secret = {"X-Secret": "62d356ee4a6f58aea1ca6bd586b5d8d50f34ef436524c0768ac36b98e51fcd68"}
    url = f"https://api.pons.com/v1/dictionary?q={word}&l=dees"
    response = requests.get(url, headers=secret)
    print(f"pons -> {response.status_code}")
    data = response.json()
    with pathlib.Path("_pons.json").open("w") as fp:
        print(json.dumps(data, indent=4), file=fp)

def get_verbcc(word):
    url = "http://localhost:8000/conjugate/es/{word}"
    response = requests.get(url)
    print(f"verbcc -> {response.status_code}")
    data = response.json()
    with pathlib.Path("_verbcc.json").open("w") as fp:
        print(json.dumps(data, indent=4), file=fp)



if __name__ == '__main__':
    #word = "poner"
    word = "poder"
    #word = "callar"
    word = "aburrir"
    get_spanish_to_german(word)
#    get_pons(word)
 #   get_verbcc(word)

  #  a = set(["first-person", "singular", "present"])
   # b = set(["first-person", "present", "singular"])

    #print(a == b)

#
# wget -O - --no-check-certificate --header "X-Secret: 62d356ee4a6f58aea1ca6bd586b5d8d50f34ef436524c0768ac36b98e51fcd68" "https://api.pons.com/v1/dictionary?q=casa&l=dees"