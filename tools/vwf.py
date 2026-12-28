"""Variable-width ASCII font patch for SLPS-01337.

All code, widths and glyphs live in the tail of the 12x12 glyph bitmap table
(rare kanji slots), which is part of the EXE image, so no new RAM is used.
"""
import json, os, struct
from keystone import Ks, KS_ARCH_MIPS, KS_MODE_MIPS32, KS_MODE_LITTLE_ENDIAN
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FBASE = 0x8000F800; GLYPHS = 0x800C6C88; NGLYPH = 1756
SLOTS = 190                                   # glyph slots taken from the end of the table
FIRST = NGLYPH-SLOTS; BLOCK = GLYPHS+FIRST*18; END = GLYPHS+NGLYPH*18
ASCII_SLOT = FIRST                            # slot of 0x20
WIDTHS = BLOCK+96*18                          # 96 bytes
ADV = WIDTHS+96; TOG = ADV+1; HALF = ADV+2; PAIRS = ADV+4; CODE = PAIRS+128   # HALF: letter-pair state, PAIRS: 64 pairs for bytes A0-DF
RELOC_FIRST, RELOC_N = 153, 78
SIZES = 0x800C56D0

def font():
    g = json.load(open(os.path.join(ROOT, 'work/ui/font-12.json')))['glyphs']; bits = bytearray(); w = bytearray()
    for c in range(0x20, 0x80):
        adv, rows = g.get(chr(c), (3, ['0']*12)); v = int(''.join(r.ljust(12, '0')[:12] for r in rows), 2)
        bits += v.to_bytes(18, 'big'); w.append(adv)
    return bytes(bits), bytes(w)
WIDTH = font()[1]
def text_width(s): return sum(WIDTH[ord(c)-0x20] if 0x20 <= ord(c) < 0x80 else 13 for c in s)

def asm(src, addr):
    import re
    src = re.sub(r'\b([1-4])[fb]\b', r'L\1', src); src = re.sub(r'(?m)^([1-4]):', r'L\1:', src)
    code, _ = Ks(KS_ARCH_MIPS, KS_MODE_MIPS32 | KS_MODE_LITTLE_ENDIAN).asm('.set noreorder\n'+src, addr)
    return bytes(code)
def br(a, t): return struct.pack('<I', 0x10000000 | ((t-a-4) >> 2) & 0xFFFF)
def hi(a): return (a+0x8000) >> 16
def lo(a): return ((a & 0xFFFF) ^ 0x8000)-0x8000

def hooks():
    """name -> source; assembled in order. R3000: a load result is not usable in the next instruction."""
    A = dict(ahi=hi(ADV), alo=lo(ADV), whi=hi(WIDTHS), wlo=lo(WIDTHS)-0x20, thi=hi(TOG), tlo=lo(TOG), fhi=hi(HALF), flo=lo(HALF), phi=hi(PAIRS-0x140), plo=lo(PAIRS-0x140), plo1=lo(PAIRS-0x140)+1)
    F = lambda s: s.format(**A)
    setadv = 'lui $v1, {ahi}\nsb $v0, {alo}($v1)\n'
    return [
     # dialogue box: a0 = text pointer, a1 = byte
     # bytes A0-DF are letter pairs: the first visit draws letter 1 and keeps the pointer, the second draws letter 2
     ('box_char', F('addiu $v0, $a1, -0xa0\nsltiu $v0, $v0, 0x40\nbeqz $v0, 2f\nlui $v1, {fhi}\n'
        'lhu $t0, {flo}($v1)\nandi $t1, $a0, 0xffff\nsll $a1, $a1, 1\nlui $t2, {phi}\naddu $t2, $t2, $a1\n'
        'beq $t0, $t1, 3f\nsh $zero, {flo}($v1)\nsh $t1, {flo}($v1)\nlbu $a1, {plo}($t2)\nj 4f\nmove $v0, $a0\n'
        '3: lbu $a1, {plo1}($t2)\nj 4f\naddiu $v0, $a0, 1\n'
        '2: addiu $v0, $a1, -0x20\nsltiu $v0, $v0, 0x60\nbeqz $v0, 1f\naddiu $v0, $a0, 1\n'
        '4: sw $v0, 0x30($sp)\nlui $v0, {whi}\naddu $v0, $v0, $a1\nlbu $v0, {wlo}($v0)\nmove $a2, $a1\n'+setadv+
        'j 0x800284c8\nnop\n1: addiu $v0, $zero, 13\n'+setadv+'j 0x8002848c\nnop\n')),
     ('free_char', F('addiu $v0, $a1, -0x20\nsltiu $v0, $v0, 0x60\nbeqz $v0, 1f\naddiu $v0, $a0, 1\n'
        'sw $v0, 0x254($sp)\nlui $v0, {whi}\naddu $v0, $v0, $a1\nlbu $v0, {wlo}($v0)\naddiu $s0, $s0, 1\n'+setadv+
        'j 0x80028898\nmove $v1, $a1\n1: lhu $v0, 0xe0($gp)\nnop\n'+setadv+'j 0x8002885c\nnop\n')),
     ('box_step', F('lui $v1, {ahi}\nlbu $v1, {alo}($v1)\nnop\naddu $s1, $s1, $v1\njr $ra\nlhu $v0, 0xdc($gp)\n')),
     ('free_step', F('lui $v0, {ahi}\nlbu $v0, {alo}($v0)\njr $ra\nnop\n')),
     # letter delay: every second narrow glyph is free, so English prints at the Japanese pace
     ('delay', F('lui $v1, {ahi}\nlbu $v0, {alo}($v1)\nnop\nsltiu $v0, $v0, 12\nbeqz $v0, 1f\nlui $v1, {thi}\n'
        'lbu $v0, {tlo}($v1)\nnop\nxori $v0, $v0, 1\nbeqz $v0, 1f\nsb $v0, {tlo}($v1)\njr $ra\nnop\n'
        '1: j 0x80028188\nnop\n')),
     # glyph index lookup: a0 = code
     ('lookup', 'sltiu $v0, $a0, 0x80\nbnez $v0, 1f\nlui $v0, 0x800d\nj 0x8001c170\naddiu $t0, $v0, -0x1800\n'
        '1: jr $ra\naddiu $v0, $a0, %d\n' % (ASCII_SLOT-0x20)),
    ]
def reloc_src(tab, start231):
    return ('addiu $v1, $a0, -%d\nsltiu $v0, $v1, %d\nbeqz $v0, 1f\nsll $v1, $v1, 1\nlui $v0, %d\naddu $v0, $v0, $v1\n'
        'lhu $v0, %d($v0)\njr $ra\nnop\n'
        '1: move $a1, $zero\nsltiu $v0, $a0, %d\nbnez $v0, 2f\nmove $a2, $zero\n'
        'addiu $a1, $zero, %d\naddiu $a2, $zero, %d\n'
        '2: lui $v1, %d\naddiu $v1, $v1, %d\nsll $v0, $a1, 2\naddu $v1, $v1, $v0\n'
        '3: sltu $v0, $a1, $a0\nbeqz $v0, 4f\nnop\nlw $v0, 0($v1)\naddiu $v1, $v1, 4\naddiu $a1, $a1, 1\nb 3b\naddu $a2, $a2, $v0\n'
        '4: jr $ra\nmove $v0, $a2\n') % (RELOC_FIRST, RELOC_N, hi(tab), lo(tab), RELOC_FIRST+RELOC_N,
        RELOC_FIRST+RELOC_N, start231, hi(SIZES), lo(SIZES))

class Exe:
    def __init__(self, data): self.d = bytearray(data)
    def get(self, a, n): return bytes(self.d[a-FBASE:a-FBASE+n])
    def put(self, a, b, expect=None):
        if expect is not None and self.get(a, len(expect)) != expect: raise SystemExit('unexpected bytes at %08x' % a)
        self.d[a-FBASE:a-FBASE+len(b)] = b
    def word(self, a): return struct.unpack('<I', self.get(a, 4))[0]

def install(e, starts, start231, pairs=()):
    """starts: 78 new relative sector starts of script banks; they are far below 0x10000 only inside X0,
    so ZZZ positions are stored as u16 multiples of 8 with the top bit... kept simple: see RELOC table (u32)."""
    bits, w = font(); e.put(BLOCK, bytes(END-BLOCK)); e.put(BLOCK, bits); e.put(WIDTHS, w); e.put(PAIRS, ''.join(pairs).encode().ljust(128, b' '))
    p = CODE; adr = {}
    for name, src in hooks():
        c = asm(src, p); e.put(p, c); adr[name] = p; p += len(c)
    tab = p; e.put(tab, struct.pack('<%dI' % RELOC_N, *starts)); p += RELOC_N*4
    src = reloc_src(tab, start231).replace('sll $v1, $v1, 1\n', 'sll $v1, $v1, 2\n').replace('lhu $v0, %d($v0)' % lo(tab), 'lw $v0, %d($v0)' % lo(tab))
    c = asm(src, p); e.put(p, c); adr['reloc'] = p; p += len(c)
    if p > END: raise SystemExit('VWF block overflow %x > %x' % (p, END))
    J = lambda a, t: e.put(a, asm('j 0x%x\nnop' % t, a)); JAL = lambda a, t: e.put(a, asm('jal 0x%x' % t, a)[:4])
    assert e.word(0x80028460) == 0x10400005 and e.word(0x80028568) == 0x2631000D and e.word(0x8001C168) == 0x3C02800D
    J(0x8002845C, adr['box_char']); J(0x80028824, adr['free_char']); J(0x8001C168, adr['lookup']); J(0x80017B68, adr['reloc'])
    e.put(0x800284D4, br(0x800284D4, 0x80028540))            # no 13px grid snapping
    JAL(0x80028560, adr['delay']); JAL(0x80028568, adr['box_step']); e.put(0x8002856C, b'\0'*4)
    e.put(0x80028580, br(0x80028580, 0x800285F4))            # no forced break in the last cell
    JAL(0x800288B4, adr['delay']); JAL(0x800288BC, adr['free_step']); e.put(0x800288C0, b'\0'*4)
    return adr, p
