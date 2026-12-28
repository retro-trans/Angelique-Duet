"""EXE disassembly helper: mips.py dis ADDR [N] | xref ADDR | func ADDR | words ADDR N"""
import struct, sys, re
from capstone import Cs, CS_ARCH_MIPS, CS_MODE_MIPS32, CS_MODE_LITTLE_ENDIAN
import os
EXE = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "work/source/files/SLPS_013.37"), "rb").read()
PC, GP, BASE, SIZE = struct.unpack_from('<4I', EXE, 0x10)
def off(a): return a-BASE+0x800
def u32(a): return struct.unpack_from('<I', EXE, off(a))[0]
md = Cs(CS_ARCH_MIPS, CS_MODE_MIPS32 | CS_MODE_LITTLE_ENDIAN); md.skipdata = True
def dis(a, n):
    return list(md.disasm(EXE[off(a):off(a)+n*4], a))
def func(a):
    s = a
    while not (u32(s-8) == 0x03E00008): s -= 4
    e = a
    while u32(e) != 0x03E00008: e += 4
    return s, e+8
def xref(t):
    r = []; hi = {}
    for i in range(0, SIZE, 4):
        a = BASE+i; w = u32(a); op = w >> 26
        if op in (2, 3) and ((w & 0x3FFFFFF) << 2 | 0x80000000) == t: r.append((a, 'jal' if op == 3 else 'j'))
        elif w == t: r.append((a, 'word'))
        elif op == 15: hi[(w >> 16) & 31] = (a, (w & 0xFFFF) << 16)
        elif op in (9, 13) or op >= 32:
            rs = (w >> 21) & 31; imm = w & 0xFFFF; simm = imm-0x10000 if imm & 0x8000 and op != 13 else imm
            if rs in hi and a-hi[rs][0] < 0x60 and hi[rs][1]+simm == t: r.append((a, 'ref'))
            if rs == 28 and GP and GP+simm == t: r.append((a, 'gp'))
    return r
def xrefs(targets):
    """One pass over the executable: {target: [(address, kind)]} for many targets (same rules as xref)."""
    T = {t: [] for t in targets}; hi = {}; W = struct.unpack_from('<%dI' % (SIZE//4), EXE, 0x800)
    for i, w in enumerate(W):
        op = w >> 26
        if w in T: T[w].append((BASE+i*4, 'word'))
        elif op in (2, 3):
            t = (w & 0x3FFFFFF) << 2 | 0x80000000
            if t in T: T[t].append((BASE+i*4, 'jal' if op == 3 else 'j'))
        elif op == 15: hi[(w >> 16) & 31] = (i, (w & 0xFFFF) << 16)
        elif op in (9, 13) or op >= 32:
            rs = (w >> 21) & 31; imm = w & 0xFFFF; imm = imm-0x10000 if imm & 0x8000 and op != 13 else imm; h = hi.get(rs)
            if h and i-h[0] < 0x18 and h[1]+imm in T: T[h[1]+imm].append((BASE+i*4, 'ref'))
            if rs == 28 and GP+imm in T: T[GP+imm].append((BASE+i*4, 'gp'))
    return T
if __name__ == '__main__':
    c = sys.argv[1]; a = int(sys.argv[2], 16)
    if c == 'xref':
        for x in xref(a): print(hex(x[0]), x[1])
    elif c == 'words':
        for i in range(0, int(sys.argv[3], 0), 4): print(hex(a+i*4), *['%08x' % u32(a+(i+k)*4) for k in range(4)])
    else:
        if c == 'func': s, e = func(a)
        else: s = a; e = a+4*int(sys.argv[3], 0)
        for i in dis(s, (e-s)//4): print('%08x %s %s' % (i.address, i.mnemonic, i.op_str))
