"""Convert output from translate_word_from_pons.py to an import format for anki."""
import argparse
import pathlib
import json
import sys


def prepare(inputfile):
    with pathlib.Path(inputfile).open('r') as fp:
        contents = json.load(fp)

    rlist = []
    for wordform, content in contents.items():
        gender = content["gender"]
        rmap = dict()
        if 'verb' in wordform:
            wordtype = 'Verb'
        if 'adverb'in wordform:
            wordtype = 'Adv'
        if 'adjective'in wordform:
            wordtype = 'Adj'
        elif 'noun' in wordform:
            wordtype = 'Subst'
            # get the gender of target
            for translation in content["translations"].values():
                items = translation["target"].split(' ')
                if len(items) == 2:
                    prefix = {'f': 'die', 'm': 'der'}.get(items[1], 'das')
                    translation["target"] = f'{prefix} {items[0]}'
        
        # input(json.dumps(contents, indent=4))                    

        tlist = []
        for translation in content["translations"].values():
            prefix = ""
            if gender == "feminine":
                prefix = f"la "
            elif gender == "masculine":
                prefix = f"el "
            if prefix != "":
                search = f"{prefix}{translation['headword']}"
                if translation["source"].count(search) == 0:
                    translation["source"] = translation["source"].replace(translation['headword'], search)
            translation['wordtype'] = wordtype
            
            rlist.append("{source}|{target}|{wordtype}".format(**translation))            

    return rlist

def t():
    for line in contents:
        if line.startswith('#'):
            continue
        line = line.strip('\n')
        keys = ['wordtype', 'source', 'target', 'gender']
        rmap = dict((k, v) for k, v in zip(keys, line.split('|')))
        print(rmap)
        out_translations = []
        if rmap['wordtype'] == 'noun':
            in_translations = [item.strip() for item in rmap["target"].split(',')]
            for translation in in_translations:
                items = translation.split(' ')
                if len(items) == 1:
                    out_translations.append(items[0])
                elif len(items) == 2:
                    prefix = {'f': 'die', 'm': 'der'}.get(items[1], 'das')
                    out_translations.append(f'{prefix} {items[0]}')
                else:
                    out_translations.append(translation)
            # prepend spanish source with article
            article = "la" if rmap['gender'] == 'feminine' else 'el'
            words = rmap['source'].split(' ')
            try:
                index = words.index()
            except Exception:
                pass

        else:
            out_translations.append(rmap['target'])
        if 'adjective'in rmap['wordtype']:
            rmap['wordtype'] = 'Adj'
        if 'adverb'in rmap['wordtype']:
            rmap['wordtype'] = 'Adv'
        elif 'verb' in rmap['wordtype']:
            rmap['wordtype'] = 'Verb'
        elif 'noun' in rmap['wordtype']:
            rmap['wordtype'] = 'Subst'
        rlist.append('{}|{}|{}'.format(rmap['source'], ', '.join(out_translations), rmap['wordtype']))
    return rlist


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputfile", help="output file from translate_word_from_pons.py")
    args = parser.parse_args()
    rlist = prepare(args.inputfile)
    print(rlist)

    with pathlib.Path(__file__).with_suffix('.txt').open('w') as fp:
    	print('\n'.join(rlist), file=fp)
    print(f'{fp.name} written')

