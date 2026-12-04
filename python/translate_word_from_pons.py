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
        with pathlib.Path("_translate_word_from_pons.json").open("w") as fp:
            print(json.dumps(data, indent=4), file=fp)
    else:
        with pathlib.Path("_translate_word_from_pons.json").open("r") as fp:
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

    if 1:
        print(json.dumps(rmap, indent=4))

    return rmap

    rlist = []
    for wordclass, content in rmap.items():
        gender = content['gender']
        for count, translation in content['translations'].items():
            rlist.append('{0}|{1}|{2}|{3}|{4}'.format(wordclass, translation['source'], translation['target'], gender, translation['headword']))
    return rlist


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("word", help="word to translate")
    args = parser.parse_args()

    rmap = get_pons(args.word)
    with pathlib.Path.cwd().joinpath("translation_from_pons.json").open("w") as fp:
        json.dump(rmap, fp, indent=4)
    print(f"{fp.name} written")

