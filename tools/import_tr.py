"""Merge translator output into work/translation/en/script_BBB.en.json.
usage: import_tr.py BANK FILE   FILE lines: OFFSET|English   ('/' = forced line break, tags kept)
Lints every line (tags, ASCII, fit) and reports; bad lines are not merged."""
import json, os, sys
from script import ROOT, load_bank, sizes; from units import units, tag_name; from build import lint, TR
FIX = {'\u2019': "'", '\u2018': "'", '\u201c': '"', '\u201d': '"', '\u2026': '...', '\u2014': '--', '\u2013': '-', '\u3000': ' '}
def lock(b):
    import atexit, time
    p = os.path.join(ROOT, 'work/build/import_%03d.lock' % b); os.makedirs(os.path.dirname(p), exist_ok=True)
    for _ in range(300):
        try: os.close(os.open(p, os.O_CREAT | os.O_EXCL)); atexit.register(os.remove, p); return
        except FileExistsError: time.sleep(.1)
    sys.exit('lock %s is stuck; delete it if no import is running' % p)
def main(b, path):
    lock(b)
    H, ent, tk, us = units(b); by = {u['id'][4:]: u for u in us}; f = os.path.join(TR, 'script_%03d.en.json' % b)
    cur = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}; ok = bad = 0
    for l in open(path, encoding='utf-8'):
        l = l.rstrip('\n')
        if '|' not in l: continue
        k, en = l.split('|', 1); k = k.strip(); en = en.strip()
        for a, c in FIX.items(): en = en.replace(a, c)
        u = by.get(k)
        if not u: print('UNKNOWN', k); bad += 1; continue
        err, L = lint(u, en, [tag_name(tk[n][2], tk[n][3]) for n in u['tags']])
        if err: print('BAD', k, err, '|', en); bad += 1; continue
        cur[u['id']] = en; ok += 1
    os.makedirs(TR, exist_ok=True); json.dump(dict(sorted(cur.items())), open(f, 'w', encoding='utf-8', newline='\n'), indent=0, ensure_ascii=False)
    need = [u['id'][4:] for u in us if u['id'] not in cur and 'same' not in u]
    miss = need[:12]
    if miss: print('still untranslated (first 12 of %d): %s' % (len(need), ' '.join(miss)))
    print('bank %d merged %d bad %d; bank units %d, have %d' % (b, ok, bad, len(us), len(cur)))
if __name__ == '__main__': main(int(sys.argv[1]), sys.argv[2])
