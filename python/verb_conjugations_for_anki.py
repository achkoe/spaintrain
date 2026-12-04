import json
import pathlib
import logging
import argparse
from pprint import pformat
import requests


logging.basicConfig(level=logging.ERROR, format="%(levelname)s:%(lineno)d:%(message)s")
LOGGER = logging.getLogger(__name__)


prepmap = {
    "singular": {
        "first-person": 'yo ',
        "second-person": 'tú ',
        "third-person": 'él/ella/usted '
    },
    "plural": {
        "first-person": 'nosotros/-as ',
        "second-person": 'vosotros/-as ',
        "third-person": 'ellos/ellas/ustedes '
                }
}
name_map = {
    'present': 'Presente', 
    'imperfect': 'Preterito Imperfecto', 
    'preterite': 'Preterito Indefinido', 
    'future': 'Futuro Simple', 
    'conditional': 'Conditional Simple', 
    'imperative':  'Imperativo',
}
indsub_map = {
    'indicative': '',
    'subjunctive': ' de Subjunctivo',
    'imperfect-se': ' de Subjunctivo'
}
pg_map = {
    'participle': 'das Participio',
    'gerund': 'das Gerundio',
    'infinitive': 'der Infinitivo'
}
hasonlystr = ('infinitive', 'participle', 'gerund')

level_a = set(('present', 'preterite', 'participle', 'gerund', 'imperfect', 'conditional', 'future', 'imperative', 'infinitive'))
level_b1 = set(('imperfect-se', ))
level_b2 = set(('indicative', 'subjunctive', 'imperative'))
level_c = set(('singular', 'plural'))
level_d = set(('first-person', 'second-person', 'third-person'))

ignore_tags = set((
    'masculine', 'second-person-semantically', 'object-singular', 
    # 'informal',
    'negative', 'with-vos', 'dative', 'inflection-template',
    'accusative', 'combined-form', 'table-tags', 'object-first-person', 'object-second-person',
    'formal', 'feminine', 'with-tú', 'object-plural', 'vos-form',
))


def process_input(data):
    if 0:
        with pathlib.Path("_free.json").open("r") as fp:
            data = json.load(fp)

    positions = set()
    for entry in data.get('entries', []):
        for index, form in enumerate(entry.get('forms', [])):
            if form.get('tags', []) == ['inflection-template']:
                positions.add(index)
    # length of positions == 3 ==> reflexive
    positions = sorted(list(positions))
    LOGGER.debug(f'positions -> {positions}')
    positions.append(-1)    # for later use
    positions.insert(0, 0)

    smap = dict()
    for index in range(len(positions) - 1):
        rmap = dict()
        for form in data['entries'][0]['forms'][positions[index]:positions[index + 1]]:
            tags = set(form['tags'])
            if not tags.isdisjoint(ignore_tags):
                continue

            tag = level_a.intersection(tags)	# 'present', 'preterite', 'participle', 'gerund', 'imperfect', 'conditional', 'future', 'imperative', 'infinitive'
            if len(tag) != 1:
                print(form)
                continue
            tag_a = tuple(tag)[0]
            if tag_a in ('infinitive', 'gerund', 'participle'):
                rmap.setdefault(tag_a, form['word'])
                continue

            rmap.setdefault(tag_a, dict())

            tag = level_b1.intersection(tags)	# 'imperfect-se'
            imperfect_se = len(tag) > 0

            if not imperfect_se:
                tag = level_b2.intersection(tags)	# 'indicative', 'subjunctive', 'imperative'
                if len(tag) != 1:
                    print(form)
                    continue
            
            tag_b = tuple(tag)[0]
            rmap[tag_a].setdefault(tag_b, dict())

            tag = level_c.intersection(tags)	# 'singular', 'plural'
            if len(tag) != 1:
                print(form)
                continue
            tag_c = tuple(tag)[0]
            rmap[tag_a][tag_b].setdefault(tag_c, dict())

            tag = level_d.intersection(tags)	# 'first-person', 'second-person', 'third-person'
            if len(tag) != 1:
                print(form)
                continue
            tag_d = tuple(tag)[0]
            # print(f"{tag_a} -> {tag_b} -> {tag_c} -> {tag_d} -> {form['word']}")
            if rmap[tag_a][tag_b][tag_c].get(tag_d, None) is None:
                rmap[tag_a][tag_b][tag_c][tag_d] = form['word']

        key = 'imperative'
        if key in rmap and key in rmap[key]:
            rmap[key] = rmap[key][key]

        if len(rmap) > 0:
            smap[index] = rmap

    with pathlib.Path('_processinput.json').open('w') as fp:
        json.dump(smap, fp, indent=4)

    return smap


def process_output(smap: dict, word: str):
    qalist = []
    subjuntivo_imperfect_dict = dict()
    participle = None
    for _ , container in smap.items():
        infinitivo = container.get('infinitive', word)
        if container.get('gerund', '').endswith('dose') and container.get('infinitive', '').endswith('se'):
            mode = 'reflexive'
        else:
            mode = 'indicative'
        for timestr, section in container.items():
            if timestr in hasonlystr:
                if timestr == 'infinitive':
                    continue
                question = f'Wie lauter {pg_map[timestr]} für das Verb <b>{infinitivo}</b>?'
                answer = section
                qalist.append((question, answer))
            elif timestr == 'imperative':
                question = f"Wie lautet die Konjugation des Verbs <b>{infinitivo}</b> im {name_map[timestr]}?"
                answer = []
                for singularplural, wordmap in section.items():
                    for person, word in wordmap.items():
                        prep = prepmap[singularplural][person] if mode == 'indicative' else ''
                        answer.append(f'{prep}{word}')
                answer = '<br/>'.join(answer)
                qalist.append((question, answer))
            else:
                for subsection, conjugation in section.items():
                    if timestr == 'future' and subsection == 'subjunctive':
                        continue
                    prefix = indsub_map[subsection]
                    subjuntivo_imperfect = (timestr == 'imperfect' and subsection in ('subjunctive', 'imperfect-se'))
                    if subjuntivo_imperfect is True:
                        question = f'Wie lautet die Konjugation des Verbs <b>{infinitivo}</b> im <font color="#ef2929"> {name_map[timestr]}{prefix}</font>?'
                    else:
                        question = f"Wie lautet die Konjugation des Verbs <b>{infinitivo}</b> im {name_map[timestr]}{prefix}?"
                    answer = []
                    for singularplural, wordmap in conjugation.items():
                        for person, word in wordmap.items():
                            prep = prepmap[singularplural][person] if mode == 'indicative' else ''
                            answer.append(f'{prep}{word}')
                    answer = '<br/>'.join(answer)
                    if subjuntivo_imperfect is True:
                        subjuntivo_imperfect_dict.setdefault(infinitivo, dict()).update({"question": question, subsection: answer})
                    else:
                        qalist.append((question, answer))
        
    subjuntivo_imperfect_list = []
    for key, qadict in subjuntivo_imperfect_dict.items():
        subjuntivo_imperfect_list.append((qadict["question"], "<br/><br/>".join(qadict[key] for key in qadict if key != 'question')))
    qalist.extend(subjuntivo_imperfect_list)
    return qalist


def get_conjugations(word: str):
    url = f'https://freedictionaryapi.com/api/v1/entries/es/{word}'
    response = requests.get(url, params={'translations': 'true'})
    print(f'free -> {response.status_code}')
    if response.status_code != 200:
        print(f"ERROR: {response.status_code}")
        return []
    data = response.json()
    response.raise_for_status()
    with pathlib.Path('_get_conjugations.json').open('w') as fp:
        print(json.dumps(data, indent=4), file=fp)
    return data


if __name__ == '__main__':
    loglevelmap = logging.getLevelNamesMapping()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('word', help='word to get conjugations for')
    parser.add_argument('-l', '--loglevel', dest='loglevel', default='ERROR', help=f'loglevel, one of {tuple(item.lower() for item in loglevelmap.keys())}, default ERROR')

    args = parser.parse_args()
    LOGGER.setLevel(loglevelmap[args.loglevel.upper()])
    imap = get_conjugations(args.word)
    smap = process_input(imap)
    qalist = process_output(smap, args.word)

    with pathlib.Path("verb_conjugations_for_anki.txt").open('w') as fp:
        for qa in qalist:
            print('{}|{}'.format(*qa), file=fp)
    print(f"{fp.name} written")