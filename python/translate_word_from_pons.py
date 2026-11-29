"""Get translations for spanish words from PONS."""
import requests
from types import SimpleNamespace
import json
import pathlib
import argparse
from bs4 import BeautifulSoup
from _secrets import secrets



def get_pons(word):
    if 1:
        secret = secrets['pons']
        url = f"https://api.pons.com/v1/dictionary?q={word}&l=dees"
        response = requests.get(url, headers=secret)
        if response.status_code != 200:
            print(f"ERROR: {response.status_code}")
            return []

        data = response.json()
        with pathlib.Path("_pons.json").open("w") as fp:
            print(json.dumps(data, indent=4), file=fp)
    else:
        with pathlib.Path("_pons.json").open("r") as fp:
            data = json.load(fp)


    rmap = dict()
    for hit in data[0]["hits"]:
        for rom in hit["roms"]:
            wordclass = rom.get("wordclass", "?")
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

                    tlist = tmap['translations'].setdefault(source, [])
                    if target not in tlist: 
                        tlist.append(target)

    if 0:
        print(json.dumps(rmap, indent=4))

    rlist = []
    for wordclass, content in rmap.items():
        gender = content['gender']
        for word, translations in content['translations'].items():
            rlist.append('{0}|{1}|{2}|{3}'.format(wordclass, word, ", ".join(translations), gender))
    return rlist


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("word", help="word to translate")
    args = parser.parse_args()

    rlist = get_pons(args.word)
    with pathlib.Path.cwd().joinpath("translations_from_pons.txt").open("w") as fp:
        print("\n".join(rlist), file=fp)
    print(f"{fp.name} written")

