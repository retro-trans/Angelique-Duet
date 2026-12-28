"""Copy the translation of the first occurrence into every untranslated exact repeat (same speaker and text).
Prints coverage per bank. Run after import_tr.py, before build.py."""
import json, glob, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TR = os.path.join(ROOT, 'work/translation/en')
def main():
    units = {}; tr = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'work/source/text/[0-9][0-9][0-9].working.jsonl'))):
        b = os.path.basename(f)[:3]; units[b] = [json.loads(l) for l in open(f, encoding='utf8')]
        p = os.path.join(TR, 'script_%s.en.json' % b); tr[b] = json.load(open(p, encoding='utf8')) if os.path.exists(p) else {}
    first = {k: v for d in tr.values() for k, v in d.items()}; done = total = copied = 0
    by = {}
    for us in units.values():
        for u in us:
            if u['id'] in first: by.setdefault((u['spk'], u['jp']), first[u['id']])
    for b, us in units.items():
        n = 0
        for u in us:
            if u['id'] not in tr[b]:
                t = by.get((u['spk'], u['jp']))
                if t: tr[b][u['id']] = t; n += 1
        if n:
            tr[b] = dict(sorted(tr[b].items()))
            with open(os.path.join(TR, 'script_%s.en.json' % b), 'w', encoding='utf8', newline='\n') as h: json.dump(tr[b], h, ensure_ascii=False, indent=0)
        miss = len(us)-sum(u['id'] in tr[b] for u in us); copied += n; total += len(us); done += len(us)-miss
        if miss: print('%s missing %d of %d' % (b, miss, len(us)))
    print('coverage %d / %d units (copied %d)' % (done, total, copied))
main()
