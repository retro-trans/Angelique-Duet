"""Review tool.
review.py dump BANK[-BANK] [START COUNT] [--en]   unique lines as ID|SPEAKER|Japanese|English (--en: English only)
review.py fix FILE   lines ID|new English (or ID|new English|reason); checks the format, updates every identical copy (same
                     speaker, Japanese and old English) in all banks and appends to docs/review/edits.tsv
review.py grep REGEX [--jp]   search the English (or Japanese) of all banks
review.py stats      unique line and character counts per bank"""
import json, os, re, sys, time, atexit
from script import ROOT, SCRIPT_IDS, sizes; from units import units, tag_name, SPEAKER; from build import lint, TR
from import_tr import FIX
def src(b): return [json.loads(l) for l in open(os.path.join(ROOT, 'work/source/text/%03d.working.jsonl' % b), encoding='utf-8')]
def path(b): return os.path.join(TR, 'script_%03d.en.json' % b)
def tr(b): return json.load(open(path(b), encoding='utf-8')) if os.path.exists(path(b)) else {}
def all_units():
    for b in SCRIPT_IDS:
        t = tr(b)
        for u in src(b): u['en'] = t.get(u['id'], ''); u['bank'] = b; yield u
def uniq():
    seen = set()
    for u in all_units():
        k = (u['spk'], u['jp'], u['en'])
        if k not in seen: seen.add(k); yield u
def line(u, en): 
    s = str(SPEAKER.get(u['spk'], u['spk'] or '-'))+('?%d' % u['choice'] if u['choice'] else '')
    return '|'.join([u['id'], s]+([] if en else [u['jp'].rstrip('/')])+[u['en']])
def fix(f):
    p = os.path.join(ROOT, 'work/build/review.lock'); os.makedirs(os.path.dirname(p), exist_ok=True)
    for _ in range(600):
        try: os.close(os.open(p, os.O_CREAT | os.O_EXCL)); atexit.register(os.remove, p); break
        except FileExistsError: time.sleep(.1)
    else: sys.exit('lock stuck: '+p)
    U = list(all_units()); by = {u['id']: u for u in U}; dirty = set(); log = []; ok = bad = same = 0; tk = {}
    for l in open(f, encoding='utf-8-sig'):
        l = l.rstrip('\n')
        if l.count('|') < 1: continue
        c = l.split('|'); u = by.get(c[0].strip()); en = c[1].strip(); why = c[2].strip() if len(c) > 2 else ''
        if not u: print('UNKNOWN', c[0]); bad += 1; continue
        for a, r in FIX.items(): en = en.replace(a, r)
        b = u['bank']
        if b not in tk: H, ent, k, us = units(b); tk[b] = (k, {x['id']: x for x in us})
        k, us = tk[b]; x = us[u['id']]; err, L = lint(x, en, [tag_name(k[n][2], k[n][3]) for n in x['tags']])
        if err: print('BAD', u['id'], err, '|', en); bad += 1; continue
        old = u['en']
        if old == en: same += 1; continue
        n = 0
        for v in U:
            if v is u or (v['spk'], v['jp'], v['en']) == (u['spk'], u['jp'], old): v['en'] = en; dirty.add(v['bank']); n += 1
        ok += 1; log.append('%s\t%d\t%s\t%s\t%s\n' % (u['id'], n, old, en, why))
    for b in dirty:
        json.dump({u['id']: u['en'] for u in U if u['bank'] == b and u['en']}, open(path(b)+'.tmp', 'w', encoding='utf-8', newline='\n'), indent=0, ensure_ascii=False); os.replace(path(b)+'.tmp', path(b))
    open(os.path.join(ROOT, 'docs/review/edits.tsv'), 'a', encoding='utf-8', newline='\n').writelines(log)
    print('changed %d, unchanged %d, rejected %d' % (ok, same, bad))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); a = [x for x in sys.argv[1:] if x[:2] != '--']; en = '--en' in sys.argv
    if a[0] == 'dump':
        lo, hi = (a[1].split('-')*2)[:2]; r = [u for u in uniq() if int(lo) <= u['bank'] <= int(hi)]
        s, n = map(int, a[2:4]) if len(a) > 3 else (0, 10**6); print('# %d-%d of %d' % (s, min(s+n, len(r))-1, len(r)))
        for u in r[s:s+n]: print(line(u, en))
    elif a[0] == 'fix': fix(a[1])
    elif a[0] == 'grep':
        for u in all_units():
            if re.search(a[1], u['jp' if '--jp' in sys.argv else 'en']): print(line(u, False))
    elif a[0] == 'stats':
        from collections import Counter
        c = Counter(); j = Counter(); e = Counter()
        for u in uniq(): c[u['bank']] += 1; j[u['bank']] += len(u['jp']); e[u['bank']] += len(u['en'])
        print(' '.join('%d:%d/%dk' % (b, c[b], (j[b]+e[b]//4)//1000) for b in c)); print(sum(c.values()), sum(j.values()), sum(e.values()))
