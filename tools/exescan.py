# -*- coding: utf-8 -*-
"""List Shift-JIS strings in the executable: file offset, address, slot size, reference kind, text."""
import re, json, os, sys, struct
from script import ROOT, exe
F = 0x8000F800
def scan():
    d = exe(); out = []
    pat = re.compile(rb'(?:[\x20-\x7e\x0a]|[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc])+')
    ptr = {}
    for i in range(0x800, len(d), 4):
        w, = struct.unpack_from('<I', d, i)
        if 0x80010000 <= w < 0x8010A800: ptr.setdefault(w, []).append(i)
    p = 0x800; font = (0x800C6C88-F, 0x800CE800-F+1756*2)
    while p < len(d):
        m = pat.match(d, p)
        if not m: p += 1; continue
        s = m.group(); e = m.end()
        if e < len(d) and d[e] == 0 and (d[p-1] == 0 or p+F in ptr) and re.search(rb'[\x81-\xea][\x40-\xfc]', s) and not font[0] <= p < font[1]:
            try: t = s.decode('cp932')
            except UnicodeDecodeError: p = e; continue
            jp = len(re.findall('[\u3041-\u30ff\u4e00-\u9fff\uff10-\uff5a\u3000-\u3002\u2460-\u2473]', t))
            if jp and jp*2 >= len(re.sub(r'[ -~\n]', '', t)) and not re.search('[\ue000-\uf8ff]', t):
                z = e
                while z < len(d) and d[z] == 0: z += 1
                out.append(dict(off=p, addr='%08x' % (p+F), slot=z-p-1, ptr=len(ptr.get(p+F, [])), jp=t))
        p = e+1 if e < len(d) and d[e] == 0 else e
    return out
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); r = scan()
    json.dump(r, open(os.path.join(ROOT, 'work/source/text/exe.working.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(len(r)); prev = 0
    for x in r: print('%s %d %d %s' % (x['addr'][2:], x['slot'], x['ptr'], x['jp'].replace('\n', '\\n')))
