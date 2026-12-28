"""Show any script lines in the running game (scene preview).
preview.py OUT.png ID [ID ...]   ID = 168:04c33, or 168:04c33+5 for that unit and the next five.
Needs `duck.py start --debug` and a dialogue box that is waiting for a button (any scene).

How it works: the script interpreter 0x80073FB4 keeps its read pointer in its stack frame (sp+0x18) while it waits for a button.
The tool replaces the script bytes at that pointer with "text, next page" for the chosen units, taken from the current
translation with the same line breaking and letter-pair codes as the build, and presses Circle through them. Only RAM changes; the old
bytes are written back at the end, but reload a save state before playing on. Choice lists are shown as plain pages and the
portrait stays the one on screen: characters that are not in the scene cannot be called up."""
import sys, os, struct, subprocess, json, re
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), r'E:\Emu\DuckStationAI']
DUCK = r'E:\Emu\DuckStationAI\duck.py'; LATEST = r'E:\Emu\DuckStationAI\latest.png'
GP = 0x800EBAE8; ENTRY = 0x80073FB4
import debugger
from script import *; from units import units, SPEAKER
import build
def act(*a): subprocess.run(['py', '-3.11', DUCK, 'act', *a], capture_output=True, check=True)
def u32(d, a): return struct.unpack('<I', d.read(a, 4))[0]
def frame(d):
    """Address of the live read pointer: the innermost stack word that lies in the script buffer and belongs to 0x80073FB4's frame."""
    sp = 0x801FE000; lo, hi = u32(d, GP+0x840), u32(d, GP+0x844); s = d.read(sp, 0x2000)
    callers = {0x8007444C, 0x80074548, 0x8007458C, 0x800747F0, 0x80074848, 0x80074950}
    for o in range(0, len(s)-0x38, 4):
        w = struct.unpack_from('<I', s, o+0x34)[0]; p = struct.unpack_from('<I', s, o+0x18)[0]
        if w in callers and lo <= p <= hi: return sp+o+0x18, p, lo, hi
    raise SystemExit('no waiting dialogue box found')
def poke(d, a, b):
    for i in range(0, len(b), 512): c = b[i:i+512]; d.expect_ok('M%x,%x:%s' % (a+i, len(c), c.hex()))
    if d.read(a, len(b)) != b: raise SystemExit('write failed')
def page(tk, u, en, pairs=()):
    tags = [build.tag_name(tk[n][2], tk[n][3]) for n in u['tags']]; err, L = build.lint(u, en, tags); ti = iter(u['tags']); b = b''
    if err: print(u['id'], err)
    for k, l in enumerate(L):
        for x in l:
            if x[0] == '{':
                y = tk[next(ti)]
                if y[2] != 143: b += b'$'+struct.pack('<H', y[2])+b''.join(v+b'\0' if isinstance(v, bytes) else struct.pack('<I', v) for v in y[3])
            else: b += build.pack(x, () if u['choice'] else pairs)+b'\0'
        if k < len(L)-1: b += b'@R'
    return b+b'@R$\x17\0'
def main():
    a = sys.argv[1:]; out = a.pop(0); tr = build.load_tr(); pages = []; ids = []; pairs = json.load(open(os.path.join(ROOT, 'work/build/pairs.json')))
    for x in a:
        m = re.match(r'(\d+):([0-9a-f]+)(?:\+(\d+))?$', x); H, ent, tk, us = units(int(m[1])); k = [u['id'] for u in us].index('%s:%s' % (m[1], m[2]))
        for u in us[k:k+1+int(m[3] or 0)]: pages.append(page(tk, u, tr[u['id']], pairs if m[1] in ('167', '193') else ())); ids.append(u['id'])
    from PIL import Image
    pid = int(open(os.path.join(os.path.dirname(DUCK), 'pid')).read()); shots = []; data = b''.join(pages)+b' \0@R$\x17\0'*3
    with debugger.Debugger(pid) as d:
        where, p, lo, hi = frame(d)
        if p+len(data) > hi: raise SystemExit('not enough script room at the pointer: %d of %d' % (hi-p, len(data)))
        old = d.read(p, len(data)); poke(d, p, data)
    for i in ids:
        act('circle:50', 'wait:700'); shots.append(Image.open(LATEST).convert('RGB').resize((400, 300)))
    with debugger.Debugger(pid) as d: poke(d, p, old)
    n = min(4, len(shots)); o = Image.new('RGB', (n*400, (len(shots)+n-1)//n*300))
    for i, s in enumerate(shots): o.paste(s, (i % n*400, i//n*300))
    o.save(out); print(len(ids), 'pages', ids[0], '-', ids[-1])
if __name__ == '__main__': main()
