"""Split script banks into translation units (one text box or one choice list each).

Unit text markup:  '/' line break in the original, '{k}' the k-th inline command
(kept in order), '{N0}','{R}' etc. for run-time names (see NAME_TAGS).
Units never cross jump targets, entry points, page waits or flow control.
"""
import json, os, re, sys, hashlib
from script import *
SPEAKER = {56: 'PLAYER', 57: 'RIVAL', 58: 'Julious', 59: 'Clavis', 60: 'Randy', 61: 'Lumiale', 62: 'Oscar', 63: 'Marcel',
           64: 'Zephel', 65: 'Olivie', 66: 'Luva', 69: 'Dia', 67: 'Resident', 68: 'RivalResident', 70: 'Sara', 71: 'Pastha', 72: 'Queen', 80: 'Angelique', 81: 'Rosalia'}
WAIT = (22, 23, 145)   # key waits and page clear
FLOW = set([2, 3, 4, 5, 6, 7, 9, 21, 24, 25]) | set(range(10, 21))
CHOICE = {3: 3, 4: 4, 5: 4, 6: 4, 7: 4}
INLINE = set(range(29, 55)) | {155, 156, 157}           # commands that print text
def tag_name(op, a):
    s = a[0].decode() if a and isinstance(a[0], bytes) else ('' if not a else str(a[0]))
    return '%d%s' % (op, ':'+s if s else '')

def units(i, t=None):
    """yield dicts: id, first,last token index, speaker, tags(list of token idx), text, choice"""
    H, ent, tk, _ = tokenize(load_bank(i, t))
    cut = set(ent) | {v for x in tk if x[1] == 'op' for k, v in zip(argspec(x[2]), x[3]) if k == 'j'}
    out = []; cur = []; spk = None; choice = 0; lines = 0
    def flush():
        nonlocal cur
        # trim leading/trailing non-printing commands
        a = 0; b = len(cur)
        pr = lambda n: tk[n][1] in ('txt',) or (tk[n][1] == 'op' and tk[n][2] in INLINE)
        while a < b and not pr(cur[a][0]): a += 1
        while b > a and not (pr(cur[b-1][0]) or tk[cur[b-1][0]][1] == 'nl'): b -= 1
        seg = cur[a:b]; cur = []
        if not any(tk[n][1] == 'txt' for n, _ in seg): return
        txt = ''; tags = []
        for n, _ in seg:
            x = tk[n]
            if x[1] == 'txt': txt += x[2].decode('cp932')
            elif x[1] == 'nl': txt += '/'
            else: txt += '{%s}' % tag_name(x[2], x[3]); tags.append(n)
        out.append(dict(id='%03d:%05x' % (i, tk[seg[0][0]][0]), a=seg[0][0], b=seg[-1][0]+1, spk=seg[0][1], tags=tags, jp=txt, choice=seg_choice))
    seg_choice = 0
    for n, x in enumerate(tk):
        if x[0] in cut and cur and not choice: flush()
        if x[0] in cut: spk = spk if choice else None
        if x[1] == 'op':
            op = x[2]
            if 56 <= op <= 92: spk = op
            if op in CHOICE: flush(); choice = seg_choice = CHOICE[op]; continue
            if (op in WAIT or op in FLOW):
                if op in WAIT or not choice: flush()
                if op not in WAIT or True: 
                    if op == 22: spk = None
                    if not choice: continue
        cur.append((n, spk))
        if choice and x[1] == 'nl':
            choice -= 1
            if not choice: flush(); seg_choice = 0
    flush(); return H, ent, tk, out

if __name__ == '__main__':
    os.makedirs(os.path.join(ROOT, 'work/source/text'), exist_ok=True)
    t = sizes(); seen = {}; tot = 0; ch = 0; uch = 0; mx = 0
    for i in SCRIPT_IDS:
        H, ent, tk, us = units(i, t)
        with open(os.path.join(ROOT, 'work/source/text/%03d.working.jsonl' % i), 'w', encoding='utf-8', newline='\n') as f:
            for u in us:
                key = u['jp']; n = len(re.sub(r'\{.*?\}|/', '', key)); tot += 1; ch += n
                if key not in seen: seen[key] = u['id']; uch += n
                else: u['same'] = seen[key]
                u['sha'] = hashlib.sha1(key.encode()).hexdigest()[:10]
                f.write(json.dumps(u, ensure_ascii=False)+'\n')
        # coverage: every txt token is inside a unit
        cov = set(n for u in us for n in range(u['a'], u['b'])); miss = [n for n, x in enumerate(tk) if x[1] == 'txt' and n not in cov]
        assert not miss, (i, len(miss))
    print('units', tot, 'unique', len(seen), 'chars', ch, 'unique chars', uch)
