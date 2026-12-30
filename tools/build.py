"""Build the patched disc: translations -> banks -> relocated files -> VWF EXE -> BIN/CUE.
usage: build.py [--version 0.8.2] [--strict]"""
import argparse, glob, json, os, re, shutil, struct, sys, time
from script import *; from units import units, INLINE, WAIT, tag_name
import vwf, psxdisc
TR = os.path.join(ROOT, 'work/translation/en'); SRC = os.path.join(ROOT, 'Angelique Duet (Japan).bin')
X0 = 526; SAFE = {161: 0x8800, 187: 0x8800}      # map banks: stay at 0x8016F000 while another bank loads at 0x80177800
NAMEW = {29: 62, 30: 62, 157: 13}                         # reserved pixels for run-time names
def tagw(t): return 58 if t.endswith('_LAND') else 20 if t.endswith('_POW') else NAMEW.get(int(t.split(':')[0]), 66)
TOK = re.compile(r'\{[^}]*\}|/|\s+|[^\s/{]+')

def limits(u):
    # a portrait leaves 195 px; only text that was wider in the original is known to have the full box
    wide = max(vwf.text_width(re.sub(r'\{[^}]*\}', '', l)) for l in u['jp'].split('/'))
    return 273 if wide > 200 else 195
def wrap(u, en):
    """English unit text -> list of lines; each line is a list of str / tag. '/' forces a break."""
    lim = limits(u); lines = [[]]; w = 0; pend = []      # pend: current unbreakable word
    def width(seq): return sum(tagw(x[1:-1]) if x[0] == '{' and int(re.match(r'\d+', x[1:]).group()) in INLINE else 0 if x[0] == '{' else vwf.text_width(x) for x in seq)
    def put():
        nonlocal w, pend
        if not pend: return
        pw = width(pend); sp = vwf.text_width(' ') if gap and lines[-1] else 0
        if w and w+sp+pw > lim: lines.append([]); w = 0; sp = 0
        if sp: lines[-1].append(' '); w += sp
        lines[-1] += pend; w += pw; pend = []
    gap = False
    for m in TOK.findall(en):
        if m == '/': put(); lines.append([]); w = 0; gap = False
        elif m.isspace(): put(); gap = True
        else: pend.append(m)
    put(); return lines
def lint(u, en, src_tags):
    err = []
    got = [x for x in re.findall(r'\{([^}]*)\}', en)]
    if got != src_tags: err.append('tags %s != %s' % (got, src_tags))
    if re.search(r'[^\x20-\x7e]', en): err.append('non-ascii')
    L = wrap(u, en); n = len(L)
    if u['choice']:
        if n != u['choice']: err.append('choice lines %d != %d' % (n, u['choice']))
    elif n > 4 and '{145}' not in en: err.append('%d lines' % n)
    for l in L:
        s = ''.join(x for x in l if x[0] != '{')
        if len(s) > 62 and u['choice']: err.append('choice >62 bytes')
    return err, L

def load_tr():
    tr = {}
    for f in sorted(glob.glob(os.path.join(TR, 'script*.en.json'))): tr.update(json.load(open(f, encoding='utf-8')))
    return tr
def train(texts, n=64):
    """Most useful letter pairs, best first (greedy, no nesting)."""
    from collections import Counter
    c = Counter(texts); out = []
    for _ in range(n):
        k = Counter()
        for s, m in c.items():
            for x, y in zip(s, s[1:]):
                if ' ' <= x <= '~' and ' ' <= y <= '~' and '%' not in x+y: k[x+y] += m
        p = min(k, key=lambda q: (-k[q], q)); code = chr(0x100+len(out)); out.append(p)
        d = Counter()
        for s, m in c.items(): d[s.replace(p, code)] += m
        c = d
    return out
def pack(s, pairs):
    s = s.replace('%', '%%')
    for k, p in enumerate(pairs): s = s.replace(p, chr(0x100+k))
    return bytes(ord(c) if ord(c) < 0x80 else ord(c)-0x100+0xA0 for c in s)
def narration(ent, tk, us):
    """Units printed one line per record on a page of fixed height (runs of one-line entries ended by op 24): must not wrap."""
    out = set(); run = []
    for u in us+[None]:
        if u and u['b'] < len(tk) and tk[u['b']][1:3] == ('op', 24) and '/' not in u['jp'].rstrip('/') and tk[u['a']][0] in ent: run.append(u['id']); continue
        if len(run) > 2: out |= set(run)
        run = []
    return out
def build_bank(i, t, tr, idx, stats, pairs=()):
    H, ent, tk, us = units(i, t); out = []; p = 0; single = narration(ent, tk, us)
    for u in us:
        en = tr.get(u['id']) or tr.get(idx.get(u['jp'], ''))
        stats['units'] += 1
        if not en: continue
        tags = [tag_name(tk[n][2], tk[n][3]) for n in u['tags']]; err, L = lint(u, en, tags)
        if u['id'] in single and len(L) > 1: err = err+['narration line wraps']
        if err: stats['err'].append((u['id'], err)); continue
        stats['done'] += 1; out += tk[p:u['a']]; first = tk[u['a']][0]; ti = iter(u['tags']); new = []
        for k, l in enumerate(L):
            s = ''
            for x in l+[None]:
                if x is None or x[0] == '{':
                    if s: new.append([None, 'txt', pack(s, () if u['choice'] else pairs)]); s = ''
                    if x: y = tk[next(ti)]; new.append([None]+list(y[1:]))
                else: s += x
            if k < len(L)-1 or tk[u['b']-1][1] == 'nl': new.append([None, 'nl'])
        new[0][0] = first; out += [tuple(x) for x in new]; p = u['b']
        # jump targets inside a unit are impossible by construction, except choice lines
    out += tk[p:]; return assemble(H, ent, out)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--version', default='0.8.2'); ap.add_argument('--strict', action='store_true'); a = ap.parse_args()
    for x in ('build', 'output'): os.makedirs(os.path.join(ROOT, 'work', x), exist_ok=True)
    t0 = time.time(); e = exe(); t = sizes(e); st = starts(t); tr = load_tr(); idx = {}
    for i in SCRIPT_IDS:
        for l in open(os.path.join(ROOT, 'work/source/text/%03d.working.jsonl' % i), encoding='utf-8'):
            u = json.loads(l)
            if u['id'] in tr: idx.setdefault(u['jp'], u['id'])
    stats = dict(units=0, done=0, err=[]); banks = {i: build_bank(i, t, tr, idx, stats) for i in SCRIPT_IDS}; pairs = []; big = [i for i in SCRIPT_IDS if len(banks[i]) > SAFE.get(i, 0x1E000)]
    if big:          # letter-pair codes for banks over the script buffer size
        pairs = train([re.sub(r'\{[^}]*\}|/', '\n', v) for k, v in tr.items() if int(k[:3]) in big]); junk = dict(units=0, done=0, err=[])
        for i in big: n = len(banks[i]); banks[i] = build_bank(i, t, tr, idx, junk, pairs); print('bank %d packed %d -> %d' % (i, n, len(banks[i])))
    json.dump(pairs, open(os.path.join(ROOT, 'work/build/pairs.json'), 'w'))      # for preview.py
    for x in stats['err'][:20]: print('ERR', *x)
    if stats['err'] and a.strict: sys.exit('%d errors' % len(stats['err']))
    # lay banks out in the original 153-230 range, overflow into ZZZ.BIN
    pos = st[153]; lim = st[231]; z = 274433-X0; zend = z+13500; new = []; ex = vwf.Exe(e)
    for i in SCRIPT_IDS:
        n = (len(banks[i])+2047)//2048; cap = SAFE.get(i, 0x1E000)
        if len(banks[i]) > cap: sys.exit('bank %d too large: %d > %d' % (i, len(banks[i]), cap))
        if pos+n <= lim: new.append(pos); pos += n
        else: new.append(z); z += n; assert z <= zend
        ex.put(TABLE+i*4, struct.pack('<I', n))
    adr, end = vwf.install(ex, new, st[231], pairs); strings = os.path.join(ROOT, 'tools/exestr.py')
    if os.path.exists(strings): import exestr; exestr.apply(ex, end+3 & ~3)
    out = os.path.join(ROOT, 'work/output/Angelique Duet (English v%s)' % a.version); rec = os.path.join(ROOT, 'work/build/touched_%s.json' % a.version)
    touched = set(json.load(open(rec))) if os.path.exists(rec) and os.path.exists(out+'.bin') else None
    if touched is None or os.path.getsize(out+'.bin') != os.path.getsize(SRC): shutil.copyfile(SRC, out+'.bin'); touched = set()
    src = psxdisc.Disc(SRC); now = set()
    d = psxdisc.Disc(out+'.bin', 'r+b'); wr = 0
    def store(lba, data):
        nonlocal wr
        old = src.read(lba, (len(data)+2047)//2048*2048); cur = d.read(lba, len(old))
        for k in range(0, len(data), 2048):
            s = bytes(data[k:k+2048]).ljust(2048, b'\0')
            if old[k:k+2048] != s: now.add(lba+k//2048)
            if cur[k:k+2048] != s: d.write_sector(lba+k//2048, s); wr += 1
    store(24, ex.d)
    import images
    for f, b in images.edits().items(): store(X0+st[f], b)
    for i, s in zip(SCRIPT_IDS, new): store(X0+s, banks[i])
    import captions
    for lba, new_clip, _ in captions.rendered():      # subtitled movies: whole raw sectors, already with valid EDC/ECC (checked by verify.py)
        old = src.raw(lba, len(new_clip)//2352); cur = d.raw(lba, len(new_clip)//2352); d.f.flush()
        for k in range(0, len(old), 2352):
            s = new_clip[k:k+2352]
            if old[k:k+2352] != s: now.add(lba+k//2352)
            if cur[k:k+2352] != s: d.f.seek(lba*2352+k); d.f.write(s); wr += 1
    for x in touched-now: d.f.seek(x*2352); d.f.write(src.raw(x))      # restore sectors no longer patched
    json.dump(sorted(now), open(rec, 'w')); d.f.close(); open(out+'.cue', 'w').write('FILE "%s.bin" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n' % os.path.basename(out))
    print('v%s units %d/%d errors %d; sectors written %d; ZZZ used %d; vwf free %d; %.1fs' % (a.version, stats['done'], stats['units'], len(stats['err']), wr, z-(274433-X0), vwf.END-end, time.time()-t0))
if __name__ == '__main__': main()
