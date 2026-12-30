"""Check a written build against the original disc and the translation files: verify.py [VERSION]
1 every script bank is read back from the built disc through the patched file table; commands, arguments and jump targets must match the
  original one by one, and every unit's text must equal its English in work/translation/en
2 every sector outside the recorded list equals the original; every changed one keeps its header and has a valid EDC/ECC
3 the ISO file list is unchanged. Writes docs/coverage_VERSION.json (numbers only)."""
import sys, struct, json, re, os, hashlib, collections
import numpy as np
from script import *; from units import units, tag_name, INLINE
import psxdisc, vwf, build, captions
EL, FL, BL = np.array(psxdisc.E_LUT, np.uint32), np.array(psxdisc.F_LUT, np.uint8), np.array(psxdisc.B_LUT, np.uint8)
def valid_form1(s):
    """EDC and ECC of many raw Mode 2 Form 1 sectors at once (rows of 2352 bytes)."""
    c = np.zeros(len(s), np.uint32)
    for i in range(0x10, 0x818): c = (c >> 8) ^ EL[(c ^ s[:, i]) & 0xFF]
    ok = (s[:, 0x818:0x81C].copy().view('<u4')[:, 0] == c) & ((s[:, 0x12] & 0x20) == 0); z = s[:, 0x0C:].copy(); z[:, :4] = 0
    for major, minor, mul, inc, at in ((86, 24, 2, 86, 0x81C), (52, 43, 86, 88, 0x8C8)):
        size = major*minor; m = np.arange(major); idx = (m >> 1)*mul+(m & 1); a = np.zeros((len(s), major), np.uint8); b = a.copy()
        for _ in range(minor): t = z[:, idx]; idx = (idx+inc) % size; a ^= t; b ^= t; a = FL[a]
        a = BL[FL[a] ^ b]; ok &= (s[:, at:at+2*major] == np.concatenate((a, a ^ b), 1)).all(1)
    return ok
def main(ver='0.8.2'):
    P = os.path.join(ROOT, 'work/output/Angelique Duet (English v%s).bin' % ver); src = psxdisc.Disc(build.SRC); d = psxdisc.Disc(P); bad = []
    e0 = exe(); e = d.read(24, len(e0)); t0 = sizes(e0); t = sizes(e); s0 = starts(t0); tr = build.load_tr(); idx = {}
    rd = lambda a, n: e[a-EXE_BASE:a-EXE_BASE+n]
    pairs = rd(vwf.PAIRS, 128).decode('latin1'); dec = lambda b: re.sub('%%', '%', ''.join(pairs[(c-0xA0)*2:(c-0xA0)*2+2] if 0xA0 <= c < 0xE0 else chr(c) for c in b))
    # the relocation table: 78 words, found by its unique content (first entry = original start of bank 153)
    tab = None
    for a in range(vwf.CODE, vwf.END-78*4, 4):
        w = struct.unpack('<78I', rd(a, 312))
        if w[0] == s0[153] and all(s0[153] <= x < 274433-build.X0+13500 for x in w): tab = w; break
    assert tab, 'relocation table not found'
    span = sorted((s, s+t[i], i) for i, s in zip(SCRIPT_IDS, tab))
    for x, y in zip(span, span[1:]):
        if x[1] > y[0]: bad.append(('overlap', x[2], y[2]))
    for i in SCRIPT_IDS:
        for u in units(i, t0)[3]:
            if u['id'] in tr: idx.setdefault(u['jp'], u['id'])
    per = collections.OrderedDict(); n_ok = 0; n = 0; big = 0; jp_left = 0
    for i, s in zip(SCRIPT_IDS, tab):
        b = d.read(build.X0+s, t[i]*2048); H0, ent0, tk0, us = units(i, t0); H, ent, tk, _ = tokenize(b); cap = build.SAFE.get(i, 0x1E000); big = max(big, H+tk[-1][0])
        if t[i]*2048 > cap+2047 or len(b.rstrip(b'\0')) > cap: bad.append((i, 'over the buffer'))
        ops0 = [x for x in tk0 if x[1] == 'op']; ops = [x for x in tk if x[1] == 'op']
        if len(ops0) != len(ops) or len(ent0) != len(ent): bad.append((i, 'command count', len(ops0), len(ops))); continue
        # jump targets: old offset -> new offset must be one consistent, increasing map
        m = dict(zip(ent0, ent)); pos = {x[0] for x in tk}
        for a, c in zip(ops0, ops):
            if a[2] != c[2]: bad.append((i, 'command', hex(a[0]), a[2], c[2])); break
            for k, x, y in zip(argspec(a[2]), a[3], c[3]):
                if k == 'j':
                    if m.setdefault(x, y) != y: bad.append((i, 'jump', hex(a[0])))
                elif x != y: bad.append((i, 'argument', hex(a[0])))
        q = sorted(m.items())
        if any(y not in pos for _, y in q) or any(y1 >= y2 for (_, y1), (_, y2) in zip(q, q[1:])): bad.append((i, 'jump order'))
        # text between two commands: same number of non-printing neighbours, so compare unit by unit through the command counter
        def runs(tokens, f):      # command index -> printed text before it
            out = collections.defaultdict(str); k = 0
            for x in tokens:
                if x[1] == 'txt': out[k] += f(x[2])
                elif x[1] == 'nl': out[k] += '\n'
                elif x[1] == 'op': k += 1
            return out
        R = runs(tk, dec); cnt = []; k = 0
        for x in tk0: cnt.append(k); k += x[1] == 'op'
        ok = 0
        for u in us:
            n += 1; en = tr.get(u['id']) or tr.get(idx.get(u['jp'], ''), ''); sp = lambda z: re.sub(r'[\s/]+', '', z)
            want = [sp(z) for z in re.split(r'\{[^}]*\}', en)]; a = cnt[u['a']]; got = [sp(R[a+j]) for j in range(len(want))]
            # the last/first runs may touch the neighbouring unit when no command separates them
            if en and all(w == g or (w and w in g) for w, g in zip(want, got)): ok += 1
            else: bad.append((u['id'], 'text differs', want[:2], got[:2]))
        for z in tk:
            if z[1] == 'txt' and re.search(rb'[\x81-\x9f\xe0-\xfc]', z[2]): jp_left += 1
        n_ok += ok; per['%03d' % i] = [ok, len(us)]
    # sectors
    touched = set(json.load(open(os.path.join(ROOT, 'work/build/touched_%s.json' % ver)))); f, g = open(build.SRC, 'rb'), open(P, 'rb'); lba = 0; diff = set(); C = 2352*8192
    if src.n != d.n: bad.append(('disc size', src.n, d.n))
    while True:
        a, b = f.read(C), g.read(C)
        if not a: break
        if a != b:
            x = (np.frombuffer(a, np.uint8) != np.frombuffer(b, np.uint8)).reshape(-1, 2352); diff |= set((lba+np.nonzero(x.any(1))[0]).tolist())
        lba += 8192
    if diff != touched: bad.append(('sectors differ from the record', len(diff-touched), len(touched-diff)))
    D = sorted(diff)
    for k in range(0, len(D), 4096):
        q = D[k:k+4096]; a, b = [np.frombuffer(b''.join(z.raw(x) for x in q), np.uint8).reshape(-1, 2352) for z in (src, d)]
        bad += [(q[j], 'header') for j in np.nonzero((a[:, :24] != b[:, :24]).any(1))[0]]; bad += [(q[j], 'EDC/ECC') for j in np.nonzero(~valid_form1(b))[0]]
    # subtitled movies: only the frames that have a subtitle may differ, the sound never
    cap = [captions.compare(src.raw(lba, len(c)//2352), d.raw(lba, len(c)//2352), fr) and len(fr) for lba, c, fr in captions.rendered()]
    key = lambda D: [(y['name'], y['lba'], y['size']) for y in D.walk()]
    if key(src) != key(d): bad.append('file list')
    h = hashlib.sha1()
    with open(P, 'rb') as g:
        for b in iter(lambda: g.read(1 << 24), b''): h.update(b)
    rep = dict(version=ver, sha1=h.hexdigest(), units_total=n, units_in_build=n_ok, japanese_text_tokens_left=jp_left, unique_lines=len(idx), exe_strings=len(json.load(open(os.path.join(build.TR, 'exe.en.json'), encoding='utf-8'))), subtitled_movies=len(cap), subtitled_frames=sum(cap), changed_sectors=len(diff), largest_bank=big, problems=len(bad), banks=per)
    json.dump(rep, open(os.path.join(ROOT, 'docs/coverage_%s.json' % ver), 'w'), indent=1); print({k: v for k, v in rep.items() if k != 'banks'})
    for x in bad[:25]: print('BAD', x)
    return len(bad)
if __name__ == '__main__': sys.exit(1 if main(*sys.argv[1:]) else 0)
