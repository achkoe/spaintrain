import requests
from types import SimpleNamespace
import json
import pathlib
from bs4 import BeautifulSoup
from _secrets import secrets



def get_pons(word):
    if 1:
        secret = secrets['pons']
        url = f"https://api.pons.com/v1/dictionary?q={word}&l=dees"
        response = requests.get(url, headers=secret)
        print(f"pons -> {response.status_code}")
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

    if 1:
        for wordclass, content in rmap.items():
            gender = content['gender']
            for word, translations in content['translations'].items():
                print('{0}|{1}|{2}|{3}'.format(wordclass, word, ", ".join(translations), gender))

if __name__ == '__main__':
    word = "callar"
    word = "poner"
    word = "indistinto"
    word = "fija"
    word = "bueno"
    word = "poder"
    word = "mujer"
    #word = "aburrir"
    get_pons(word)

"""
source <strong class="headword">aburrir</strong>
target langweilen
------------------
source <span class="idiom_proverb">me aburre</span>
target er/sie/es langweilt mich
------------------
source <strong class="headword">aburrir</strong>
target auf die Nerven gehen <span class="object-case">+<acronym title="dative">dat</acronym></span>
------------------
source <strong class="headword">aburrir</strong>
target anöden <span class="style"><acronym title="informal">inf</acronym></span>
------------------
reflexive verb
source <span class="reflection"><strong class="tilde">aburrirse</strong></span> <span class="complement">con</span>
target sich langweilen <span class="complement">bei</span> <span class="object-case">+<acronym title="dative">dat</acronym></span>
------------------
source <span class="idiom_proverb"><strong class="tilde">aburrirse</strong> de algo</span>
target <acronym title="etwas">etw</acronym> sattbekommen
------------------
source <span class="idiom_proverb"><strong class="tilde">aburrirse</strong> como una ostra</span> <span class="style"><acronym title="informal">inf</acronym></span>
target sich zu Tode langweilen
------------------
"""