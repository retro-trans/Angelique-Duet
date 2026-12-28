"""English strings and name entry for the executable. Called by build.py after the font is installed.

Strings come from work/translation/en/exe.en.json (address -> text). A string that fits its slot is written in place;
otherwise it goes to the pool and the pointer word or lui/addiu pair is changed. The pool is the unrolled name-entry
demonstration (0x80030B1C-0x8003170C), which is replaced with a short loop, so no new RAM is used."""
import json, os, struct
import vwf, mips
from vwf import asm, hi, lo, ROOT
from images import KEYS1, KEYS2
DEMO, POOL_END = 0x80030B1C, 0x8003170C
FW = lambda s: b''.join(struct.pack('>H', 0x8140 if c == ' ' else 0x824F+ord(c)-48 if c.isdigit() else 0x8260+ord(c)-65 if c.isupper() else 0x8281+ord(c)-97) for c in s)
ELEMENTS = ('Light', 'Darkness', 'Wind', 'Water', 'Fire', 'Green', 'Steel', 'Dreams', 'Earth')
# fixed-stride tables: (address, stride, count); copied or indexed, so entries may never grow
TABLES = [(0x800C5C20, 15, 18), (0x800C5D30, 5, 16), (0x800C5D80, 15, 2), (0x800C5E00, 40, 64), (0x800C6A24, 15, 18),
          (0x800D1C34, 17, 30), (0x800D1D33, 17, 15), (0x800D21F4, 20, 9), (0x800D2F48, 25, 26), (0x80011EF8, 11, 9)]
DEMO_SRC = '''addiu $sp, $sp, -0x48
sw $ra, 0x40($sp)
sw $s0, 0x30($sp)
sw $s1, 0x34($sp)
move $s0, $a0
addiu $a0, $sp, 0x10
move $a1, $zero
jal 0x80034838
addiu $a2, $zero, 0x20
jal 0x80030970
addiu $a0, $zero, 2
beqz $v0, out
move $v0, $zero
jal 0x80030970
addiu $a0, $zero, 1
beqz $v0, out
move $v0, $zero
jal 0x80030970
move $a0, $zero
beqz $v0, out
move $v0, $zero
jal 0x80031874
nop
jal 0x8001d190
move $a0, $zero
jal 0x8001f2e8
sll $s0, $s0, 3
beqz $v0, pick
lui $s1, {thi}
addiu $s0, $s0, 4
pick: addu $s1, $s1, $s0
lw $s1, {tlo}($s1)
nop
next: lbu $v0, 0($s1)
nop
beqz $v0, done
nop
lbu $a0, 2($s1)
jal 0x800309ec
lbu $a1, 3($s1)
beqz $v0, out
move $v0, $zero
addiu $a0, $sp, 0x10
move $a1, $s1
lbu $a2, 2($s1)
jal 0x80030a6c
lbu $a3, 3($s1)
beqz $v0, out
move $v0, $zero
j {nexta}
addiu $s1, $s1, 4
done: jal 0x80030970
move $a0, $zero
beqz $v0, out
move $v0, $zero
jal 0x80030970
addiu $a0, $zero, 1
beqz $v0, out
move $v0, $zero
jal 0x80030970
addiu $a0, $zero, 2
beqz $v0, out
move $v0, $zero
jal 0x8001d190
move $a0, $zero
addiu $v0, $zero, 1
out: lw $ra, 0x40($sp)
lw $s0, 0x30($sp)
lw $s1, 0x34($sp)
jr $ra
addiu $sp, $sp, 0x48
'''
# memory card title: ASCII (gp+0x88) -> full-width Shift-JIS at a0, 31 characters at most (the BIOS shows no half-width text)
TITLE_SRC = '''addiu $t0, $zero, 31
loop: lbu $v0, 0($a1)
addiu $a1, $a1, 1
beqz $v0, end
addiu $v1, $v0, -0x30
sltiu $t1, $v1, 10
bnez $t1, put
addiu $v1, $v0, 0x1f
addiu $t1, $v0, -0x41
sltiu $t1, $t1, 26
bnez $t1, put2
addiu $t1, $v0, -0x61
sltiu $t1, $t1, 26
bnez $t1, put2
addiu $v1, $v0, 0x20
addiu $t2, $zero, 0x81
j {store}
addiu $v1, $zero, 0x40
put: nop
put2: addiu $t2, $zero, 0x82
store: sb $t2, 0($a0)
sb $v1, 1($a0)
addiu $t0, $t0, -1
bnez $t0, loop
addiu $a0, $a0, 2
end: sb $zero, 0($a0)
jr $ra
sb $zero, 1($a0)
'''
def imm(e, a, new, expect):
    w = e.word(a)
    if w & 0xFFFF != expect & 0xFFFF: raise SystemExit('unexpected operand at %08x: %08x' % (a, w))
    e.put(a, struct.pack('<I', w & 0xFFFF0000 | new & 0xFFFF))
def shamt(e, a, new):
    w = e.word(a)
    if (w >> 6) & 31 != 1 or w & 0x3F not in (0, 2): raise SystemExit('unexpected shift at %08x: %08x' % (a, w))
    e.put(a, struct.pack('<I', w & ~(31 << 6) | new << 6))
def repoint(e, old, new, refs):
    if not refs: raise SystemExit('no reference to %08x' % old)
    for a, k in refs:
        if k == 'word': e.put(a, struct.pack('<I', new)); continue
        if k != 'ref': raise SystemExit('cannot repoint %s at %08x' % (k, a))
        r = (e.word(a) >> 21) & 31; h = a-4
        while not (e.word(h) >> 26 == 15 and (e.word(h) >> 16) & 31 == r): h -= 4
        for x in range(h+4, a, 4):
            w = e.word(x)
            if (w >> 21) & 31 == r and w >> 26 >= 8: raise SystemExit('shared lui at %08x for %08x' % (h, old))
        e.put(h, struct.pack('<I', e.word(h) & 0xFFFF0000 | hi(new))); e.put(a, struct.pack('<I', e.word(a) & 0xFFFF0000 | lo(new) & 0xFFFF))
def long_names(e, q, func, end, names):
    """Give some records of a name table a longer name: func(id) is moved to a stub that checks those ids first."""
    body = e.get(func, end-func); src = ''; assert e.word(end-8) == 0x03E00008
    for k, s in sorted(names.items()):
        e.put(q, s.encode()+b'\0'); src += 'addiu $v1, $zero, %d\nbne $a0, $v1, n%d\nnop\nlui $v0, %d\njr $ra\naddiu $v0, $v0, %d\nn%d: ' % (k, k, hi(q), lo(q), k); q += len(s)+1
    q = q+3 & ~3; c = asm(src+'nop', q)+body; e.put(q, c); e.put(func, asm('j 0x%x\nnop' % q, func)); return q+len(c)
def slot(e, a):
    """Usable bytes at a string: up to the next word boundary, because zero bytes after that may be data."""
    p = a-vwf.FBASE; return (e.d.index(0, p)+4 & ~3)-p-1
def field(e, base, stride, n):
    """Real length of the name field: records may hold data after the name, which must stay untouched."""
    w = stride
    for i in range(n):
        r = e.get(base+i*stride, stride); z = r.find(0)
        while 0 <= z < stride and r[z] == 0: z += 1
        if z > 0: w = min(w, z)
    return w
def keys(rows): return b''.join(bytes((ord(c), 0)) for r in rows for c in r.ljust(15))
def key_path(name):
    out = b''
    for c in name:
        y = next(i for i, r in enumerate(KEYS1) if c in r); out += bytes((ord(c), 0, KEYS1[y].index(c), y))
    return out+b'\0'*4

def apply(e, pool2=vwf.CODE+600):
    FIELD = {b: field(e, b, s, n) for b, s, n in TABLES}
    S = {int(k, 16): v for k, v in json.load(open(os.path.join(ROOT, 'work/translation/en/exe.en.json'), encoding='utf-8')).items()}
    # ---- demonstration loop, its key paths and the title converter
    e.put(DEMO, bytes(POOL_END-DEMO)); fmt = dict(thi=0, tlo=0, nexta='0x%x' % DEMO); size = len(asm(DEMO_SRC.format(**fmt), DEMO)); tab = DEMO+size
    p = tab+16; ptr = []
    for n in ('Angelique', 'Rosalia', 'Elysion', 'Felicia'): b = key_path(n); e.put(p, b); ptr.append(p); p += len(b)
    e.put(tab, struct.pack('<4I', *ptr))
    fmt.update(thi=hi(tab), tlo=lo(tab), nexta='next'); code = asm(DEMO_SRC.format(**fmt), DEMO); assert len(code) == size; e.put(DEMO, code)
    conv = p; code = asm(TITLE_SRC.format(store='store'), p); e.put(p, code); p += len(code)
    # ---- star signs: full names in a wider table (index x5 becomes x17); the slot table keeps the short forms
    for i, n in enumerate(('Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo', 'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces')): e.put(p+i*17, n.encode())
    for h, l in ((0x80032930, 0x80032934), (0x80033CEC, 0x80033CF0), (0x80033E30, 0x80033E34), (0x8009100C, 0x80091010)): imm(e, h, hi(p), 0x800C); imm(e, l, lo(p), 0x5D30)
    for a in (0x80032928, 0x80033CE4, 0x80033F00, 0x80091004):
        w = e.word(a); assert w >> 26 == 0 and w & 0x3F == 0 and (w >> 6) & 31 == 2; e.put(a, struct.pack('<I', w & ~(31 << 6) | 4 << 6))
    p += 12*17
    # ---- name entry: one byte per key, ten letters
    e.put(0x8001112C, keys(KEYS1)); e.put(0x80011074, keys(KEYS2))
    for a in (0x80031B6C, 0x80031E9C, 0x80031F04): shamt(e, a, 0)
    for a in (0x8003231C, 0x80032494): imm(e, a, 10, 7)
    # ---- Guardian element names: 0x8001EDCC(id) returned one kanji from the name record; ids 2-10 now use a table
    q = pool2; tabE = q
    for i, n in enumerate(ELEMENTS): e.put(q+i*9, n.encode())
    q = (q+84) & ~3
    code = asm('addiu $v1, $a0, -2\nsltiu $v0, $v1, 9\nbeqz $v0, orig\nsll $v0, $v1, 3\naddu $v0, $v0, $v1\nlui $v1, %d\naddiu $v1, $v1, %d\n'
               'jr $ra\naddu $v0, $v0, $v1\norig: sll $v0, $a0, 1\naddu $v0, $v0, $a0\nsll $v1, $v0, 4\nj 0x8001eddc\naddu $v0, $v0, $v1\n' % (hi(tabE), lo(tabE)), q)
    e.put(q, code); e.put(0x8001EDCC, asm('j 0x%x\nnop' % q, 0x8001EDCC)); q += len(code)
    q = long_names(e, q, 0x80024A74, 0x80024A90, {8: 'Picture Encyclopedia', 40: 'Introduction to Horse Riding'})
    q = long_names(e, q, 0x80026E0C, 0x80026E24, {1: "Baby's Breath", 2: 'Lily of the Valley'})
    # introduction caption: wider box, both lines start at x=104
    S.update({0x80013634: 'Guardian of %s'}); imm(e, 0x8008FC8C, 0x60, 0x74); imm(e, 0x8008FC98, 0x80, 0x58); imm(e, 0x8008FD4C, 0x60, 0x74); imm(e, 0x8008FD54, 0x80, 0x58)
    imm(e, 0x8008FCF4, 104, 0x80)
    for i in range(2, 11): e.put(0x800D2E70+i*2, struct.pack('<h', 104))
    # ---- date plate: digits right of "Day", weekday in the widened cell (art in images.strip)
    e.put(0x800EBE08, struct.pack('<3h', 145, 153, 161)); imm(e, 0x80058334, 0xAF, 0xB2); imm(e, 0x8005833C, 0x15, 0x17)
    # ---- numbers: one byte per digit
    for i in range(10): e.put(0x800EBCBC+i*4, bytes((57-i, 0)))
    for a in (0x80034B20, 0x80034BB4): imm(e, a, 1, 2)
    imm(e, 0x80034C0C, 1, 2)
    e.put(0x80011230, b'999\0'); e.put(0x800EBCE4, b'999\0\0\0')
    # ---- map labels: keep each label centred where the Japanese one was, inside the screen
    from images import PLACES
    W, U, V = 0x800D1AA4, 0x800EBDF0, 0x800EBDF8; old = struct.unpack('<7h', e.get(W, 14))
    for i, k in enumerate((0, 1, 2, 3, 4, 5, 6)):
        _, u, v, w = PLACES[k]; e.put(W+i*2, struct.pack('<h', w)); e.put(U+i, bytes((u,))); e.put(V+i, bytes((v,)))
        for x in (0x800D1A64, 0x800D1A84):
            c, = struct.unpack('<h', e.get(x+i*2, 2)); e.put(x+i*2, struct.pack('<h', max(6, min(314-w, c+(old[i]-w)//2))))
    # ---- memory card titles
    e.put(0x8001ACC0, asm('jal 0x%x' % conv, 0x8001ACC0)[:4]); t = FW('Angelique Duet System Data'); e.put(0x800C5074, t.ljust(slot(e, 0x800C5074), b'\0'))
    # ---- fixed names used before a name is entered, honorific suffix (English puts titles first)
    S.update({0x800101E4: 'Angelique', 0x800101F4: 'Elysion', 0x80011308: 'Angelique', 0x80011F5C: 'Elysion', 0x80011F74: "'s Priest", 0x800EBBB8: ''})
    S.update({0x80011EF8+i*11: n for i, n in enumerate(ELEMENTS)})
    inplace = moved = 0; same = {}; refs = mips.xrefs(S)
    fixed = {b+i*s: FIELD[b]-1 for b, s, n in TABLES for i in range(n)}
    order = sorted(S.items())
    for a, s in order:
        b = s.encode('ascii')
        if a in fixed: cap = fixed[a]
        else: cap = slot(e, a)
        if len(b) <= cap:
            z = e.d.index(0, a-vwf.FBASE)-(a-vwf.FBASE) if a not in fixed else cap
            e.put(a, b.ljust(max(z, len(b)), b'\0')+(b'\0' if a not in fixed else b'')); inplace += 1; continue
        if a in fixed: raise SystemExit('table entry %08x too long: %r (%d)' % (a, s, cap))
        if s not in same:
            if p+len(b)+1 <= POOL_END: at = p; p += len(b)+1
            else: at = q; q += len(b)+1
            if q > vwf.END: raise SystemExit('string pools full at %08x' % a)
            e.put(at, b+b'\0'); same[s] = at
        repoint(e, a, same[s], refs[a]); moved += 1
    print('exe strings: %d in place, %d moved; pool free %d + %d' % (inplace, moved, POOL_END-p, vwf.END-q))
if __name__ == '__main__':
    import script; apply(vwf.Exe(script.exe()))
