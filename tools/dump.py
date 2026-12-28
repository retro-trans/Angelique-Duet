"""Compact dump for translators: dump.py BANK [START COUNT] [--new]   (--new: only untranslated, unique units)"""
import sys, json, os, re, glob
from script import ROOT
from units import SPEAKER
def load(b): return [json.loads(l) for l in open(os.path.join(ROOT, 'work/source/text/%03d.working.jsonl' % b), encoding='utf-8')]
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); new = '--new' in sys.argv; a = [int(x) for x in sys.argv[1:] if x != '--new']
    us = load(a[0]); s, n = (a+[0, 99999])[1:3] if len(a) > 1 else (0, 99999)
    for u in us[s:s+n]:
        if new and 'same' in u: continue
        print('%s|%s%s|%s' % (u['id'][4:], SPEAKER.get(u['spk'], u['spk'] or '-'), '?%d' % u['choice'] if u['choice'] else '', u['jp'].rstrip('/')))
