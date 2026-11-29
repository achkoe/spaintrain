"""Convert output from translate_word_from_pons.py to an import format for anki."""
import argparse
import pathlib
import sys


def prepare(inputfile):
	with pathlib.Path(inputfile).open('r') as fp:
		contents = fp.readlines()
	rlist = []
	for line in contents:
		if line.startswith('#'):
			continue
		line = line.strip('\n')
		keys = ['wordtype', 'source', 'target', 'gender']
		rmap = dict((k, v) for k, v in zip(keys, line.split('|')))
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
					print(f'ERROR: {items}')
					sys.exit(1)
		else:
			out_translations.append(rmap['target'])
		if 'verb' in rmap['wordtype']:
			rmap['wordtype'] = 'Verb'
		elif 'adjective'in rmap['wordtype']:
			rmap['wordtype'] = 'Adj'
		elif 'noun' in rmap['wordtype']:
			rmap['wordtype'] = 'Subst'
		rlist.append('{}|{}|{}'.format(rmap['source'], ', '.join(out_translations), rmap['wordtype']))
	return rlist


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputfile", help="output file from translate_word_from_pons.py")
    args = parser.parse_args()
    rlist = prepare(args.inputfile)

    with pathlib.Path(__file__).with_suffix('.txt').open('w') as fp:
        print('\n'.join(rlist), file=fp)
    print(f'{fp.name} written')

