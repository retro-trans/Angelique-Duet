"""Angelique Duet script bank codec.

Bank layout: u32 header size H, then H/4-1 u32 entry offsets (relative to H),
then a byte stream. Tokens:
  "@R"                newline (no terminator)
  "$" u16 op [args]   command, see ARGS
  SJIS... NUL         text, up to NUL
Jump operands are u32 offsets relative to H.
"""
import struct, os, sys, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = os.path.join(ROOT, 'work/source/files')
TABLE = 0x800C56D0; NFILES = 340; EXE_BASE = 0x80010000 - 0x800
SCRIPT_IDS = range(153, 231)
CNT = {10: 2, 11: 3, 12: 4, 13: 8, 14: 12, 16: 2, 17: 3, 18: 4, 19: 8, 20: 12}

def exe(): return open(os.path.join(FILES, 'SLPS_013.37'), 'rb').read()
def sizes(e=None): e = e or exe(); return list(struct.unpack_from('<%dI' % NFILES, e, TABLE-EXE_BASE))
def starts(t):
    s, o = 0, []
    for v in t: o.append(s); s += v
    return o

def argspec(op):
    """Return list of 'j' (jump), 'w' (u32), 's' (NUL string)."""
    if op in (9, 15, 16, 17, 18, 19, 20) or 10 <= op <= 14:
        return ['j']*CNT.get(op, 1)
    if 29 <= op <= 54 or 56 <= op <= 92: return ['s']
    if 93 <= op <= 129: return ['w','w','w']
    return {143: 'w', 26: 'w', 27: 'w', 165: 'w', 132: 'w', 146: 'ww', 139: 'w', 168: 'w', 135: 'w', 137: 'w',
            144: 'w', 171: 'w', 134: 'w', 150: 'w', 159: 'w', 160: 'w', 154: 'w', 172: 'www', 155: 'w', 156: 'w',
            157: ''}.get(op, '')

class Bad(Exception): pass
def tokenize(b):
    """-> (H, entries, tokens) ; token = (off, kind, value...)"""
    H, = struct.unpack_from('<I', b); n = H//4-1; ent = list(struct.unpack_from('<%dI' % n, b, 4))
    p = H; out = []; end = len(b.rstrip(b'\0'))
    while p < end:
        o = p-H; c = b[p]
        if c == 0x40 and b[p+1] == 0x52: out.append((o, 'nl')); p += 2
        elif c == 0x24:
            op, = struct.unpack_from('<H', b, p+1); p += 3; a = []
            if op == 0 or op > 173: raise Bad('op %d at %x' % (op, o))
            for k in argspec(op):
                if k == 's': q = b.index(b'\0', p); a.append(b[p:q]); p = q+1
                else: a.append(struct.unpack_from('<I', b, p)[0]); p += 4
            out.append((o, 'op', op, a))
        elif c == 0: out.append((o, 'nul')); p += 1
        else:
            q = b.index(b'\0', p); out.append((o, 'txt', b[p:q])); p = q+1
    return H, ent, out, p-H

def load_bank(i, t=None):
    t = t or sizes(); s = starts(t)[i]
    with open(os.path.join(FILES, 'X0.DAT'), 'rb') as f: f.seek(s*2048); return f.read(t[i]*2048)

def assemble(H, ent, toks):
    """Rebuild a bank; jump targets/entries are old offsets remapped to new positions."""
    pos = {}; out = bytearray(); fix = []
    for t in toks:
        if t[0] is not None: pos.setdefault(t[0], len(out))
        if t[1] == 'nl': out += b'@R'
        elif t[1] == 'nul': out += b'\0'
        elif t[1] == 'txt': out += t[2]+b'\0'
        elif t[1] == 'raw': out += t[2]
        elif t[1] == 'op':
            out += b'$'+struct.pack('<H', t[2])
            for k, v in zip(argspec(t[2]), t[3]):
                if k == 's': out += v+b'\0'
                elif k == 'j': fix.append((len(out), v)); out += b'\0\0\0\0'
                else: out += struct.pack('<I', v)
    for p, v in fix: struct.pack_into('<I', out, p, pos[v])
    return struct.pack('<%dI' % (len(ent)+1), H, *[pos[e] for e in ent])+bytes(out)

if __name__ == '__main__':
    import collections
    t = sizes(); bad = 0; ops = collections.Counter(); sus = collections.Counter()
    for i in SCRIPT_IDS:
        b = load_bank(i, t)
        try:
            H, ent, tk, n = tokenize(b); pos = {x[0] for x in tk}
            je = [e for e in ent if e not in pos]; jj = [v for x in tk if x[1] == 'op' for k, v in zip(argspec(x[2]), x[3]) if k == 'j' and v not in pos]
            for x in tk:
                if x[1] == 'op': ops[x[2]] += 1
                if x[1] == 'nul': sus['nul'] += 1
                if x[1] == 'txt':
                    try: x[2].decode('cp932')
                    except Exception: sus['undec'] += 1
                    if re.search(rb'[\x01-\x09\x0b-\x1f]', x[2]): sus['ctl'] += 1; print(i, hex(x[0]+H), x[2][:30])
            ok = not je and not jj and assemble(H, ent, tk) == b[:H+n] and not any(b[H+n:])
            if not ok: bad += 1; print(i, 'badent', len(je), 'badjump', len(jj), 'rt', ok)
        except Bad as e: bad += 1; print(i, e)
    print('bad', bad, dict(sus)); print(sorted(ops.items()))
