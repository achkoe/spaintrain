"""Get translations for spanish words from PONS and convert output to an import format for anki."""
import argparse
import pathlib
import json
import sys
import requests
import textwrap
from bs4 import BeautifulSoup
from colorama import Fore, Back, Style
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
    print(f'{PONS_INTERMEDIATE_FILE.name} written')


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
    print(f"{INTERMEDIATE_FILE.name} written")


def finalize():
    with INTERMEDIATE_FILE.open('r') as fp:
        ilist = fp.read().split("\n")
    olist = []
    for linenumber, line in enumerate(ilist,1):
        items = line.split('|')
        if len(items) > 5:
            print(f"ERROR: invalid format in line {linenumber}: {line!r}")
            sys.exit(1)

        if items[0] in ('', '-'):
            print(f'ignoring line {linenumber}: {line}')
            continue
        if items[0] in ('#'):
            dmap = dict(source=set([items[1]]), target=set([items[2]]), wordtype=set([items[3]]))
            olist.append(dmap)
        elif items[0] in ('+', ):
            if len(olist) == 0:
                print(f"ERROR: in line {linenumber}: need a '#' before a '+': {line}")
                sys.exit(1)
            dmap = olist[-1]
            dmap['source'].add(items[1])
            dmap['target'].add(items[2])
            dmap['wordtype'].add(items[3])

    if len(olist) == 0:
        print("nothing selected")
        return
    
    with ANKI_OUTPUTFILE.open('w') as fp:
        for dmap in olist: 
            print("{}|{}|{}".format(
                '<br/>'.join(dmap['source']),
                '<br/>'.join(dmap['target']),
                ', '.join(dmap['wordtype'])
            ), file=fp)
    print(f"{ANKI_OUTPUTFILE.name} written")


if __name__ == '__main__':
    epilog = """
    {4}--word WORD{5}
        <word> \u2192 get_pons \u2192 {0}
                          \u2198 {1}
    {4}--inputfile INPUTFILE{5}
        {0} \u2192 prepare \u2192 {2}
                         INPUTFILE \u2197
    {4}no arguments{5}
        {2} \u2192 finalize \u2192 {3}              
    """.format(PONS_INTERMEDIATE_FILE.name, PONS_OUTPUTFILE.name, INTERMEDIATE_FILE.name, ANKI_OUTPUTFILE.name, Back.GREEN + Fore.BLACK, Style.RESET_ALL)

    thisname = pathlib.Path(__file__).name

    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
        epilog=textwrap.dedent(epilog),
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--inputfile", "-i", help=f"intermediate file from {thisname}")
    parser.add_argument("--word", help=f"word to translate {thisname}")
    args = parser.parse_args()

    if args.word is not None:
        get_pons(args.word)
    elif args.inputfile is not None:
        prepare(args.inputfile)
    else:
        finalize()


