"""Get translations for spanish words from PON and convert output to an import format for anki.

<word> -> |get_pons| -> PONS_INTERMEDIATE_FILE -> |prepare| -> INTERMEDIATE_FILE -> |finalize| -> ANKI_OUTPUTFILE
                     -> PONS_OUTPUTFILE
"""
import argparse
import pathlib
import json
import sys
import requests
from types import SimpleNamespace
from bs4 import BeautifulSoup
from _secrets import secrets


PONS_OUTPUTFILE = pathlib.Path(__file__).with_suffix('.0.json')
PONS_INTERMEDIATE_FILE = pathlib.Path(__file__).with_suffix('.1.json')
INTERMEDIATE_FILE = pathlib.Path(__file__).with_suffix('.2.txt')
ANKI_OUTPUTFILE = pathlib.Path(__file__).with_suffix('.3.txt')


def get_pons(word):
    if 1:
        secret = secrets['pons']
        url = f"https://api.pons.com/v1/dictionary?q={word}&l=dees"
        response = requests.get(url, headers=secret)
        if response.status_code != 200:
            print(f"ERROR: {response.status_code}")
            return []

        data = response.json()
        with PONS_OUTPUTFILE.open("w") as fp:
            print(json.dumps(data, indent=4), file=fp)
    else:
        with PONS_OUTPUTFILE.open("r") as fp:
            data = json.load(fp)

    count = 1
    rmap = dict()
    for hit in data[0]["hits"]:
        for rom in hit["roms"]:
            wordclass = rom.get("wordclass", "?")
            headword = rom.get('headword', '?')
            # print("wordclass: {}".format(wordclass))
            tmap = rmap.setdefault(wordclass, dict(gender='-', translations=dict()))
            for arab in rom["arabs"]:
                for translation in arab["translations"]:
                    if 'class="idiom_proverb"' in translation['source']:
                        continue
                    soup = BeautifulSoup(translation['source'], 'html.parser')
                    source = soup.get_text()
                    soup = BeautifulSoup(translation['target'], 'html.parser')
                    target = soup.get_text()

                    if wordclass == 'noun' and 'headword_full' in rom:
                        soup = BeautifulSoup(rom['headword_full'], 'html.parser')
                        for item in soup.find_all('acronym'):
                            attrs = item.attrs
                            if 'title' in attrs and attrs['title'] in ['masculine', 'feminine']:
                                tmap['gender'] = attrs['title']
    
                    if 0:
                        print("source: {}".format(source))
                        print("target: {}".format(target))
                        print('------------------')

                    tmap['translations'][count] = dict(source=source, target=target, headword=headword)
                    count += 1

    with PONS_INTERMEDIATE_FILE.open('w') as fp:
        json.dump(rmap, fp, indent=4)
    print(f'{fp.name} written')

    # rlist = []
    # for wordclass, content in rmap.items():
    #     gender = content['gender']
    #     for count, translation in content['translations'].items():
    #         rlist.append('{0}|{1}|{2}|{3}|{4}'.format(wordclass, translation['source'], translation['target'], gender, translation['headword']))

    #     for item in rlist:
    #         print(item, file=fp)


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
            
            rlist.append("|{source}|{target}|{wordtype}|".format(**translation))            

    with INTERMEDIATE_FILE.open('w') as fp:
        for item in rlist:
            print(item, file=fp)
    print(f"{INTERMEDIATE_FILE} written")


def finalize():
    with INTERMEDIATE_FILE.open('r') as fp:
        ilist = fp.read().split("\n")
    olist = []
    for linenumber, line in enumerate(ilist,1):
        items = line.split('|')

        if items[0] in ('', '-'):
            print(f'ignoring line {linenumber}: {line}')
            continue

        dmap = dict((key, item) for key, item in zip(('source', 'target', "wordclass"), line.split('|')[1:]))
        olist.append(dmap)

    # for item in olist: print(item)
        
    source = set(dmap['source'] for dmap in olist)
    target = set(dmap['target'] for dmap in olist)
    source = '<br/>'.join(source)
    target = '<br/>'.join(target)
    print(f'{source}|{target}')


if __name__ == '__main__':
    thisname = pathlib.Path(__file__).name
    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
         epilog="\n".join(__doc__.splitlines()[1:]),
         formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--inputfile", help=f"intermediate file from {thisname}")
    parser.add_argument("--word", help=f"word to translate {thisname}")
    args = parser.parse_args()

    if args.word is not None:
        get_pons(args.word)
    elif args.inputfile is not None:
        prepare(args.inputfile)
    else:
        finalize()


