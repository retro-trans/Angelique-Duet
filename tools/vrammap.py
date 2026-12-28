"""Map a VRAM dump (1 MiB raw) to disc files: vrammap.py DUMP.bin [y0 y1]
Looks up 24-byte runs of every 8th row, 32-byte columns, in X0.DAT and the EXE."""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import script, bisect
def main():
    v = open(sys.argv[1], 'rb').read()
    x0 = open(os.path.join(script.FILES, 'X0.DAT'), 'rb').read(); e = script.exe()
    st = script.starts(script.sizes())[:299]
    hit = collections.OrderedDict()
    for y in range(0, 512, 8):
        for x in range(0, 2048, 64):
            k = v[y*2048+x:y*2048+x+24]
            if len(set(k)) < 6: continue
            p = x0.find(k)
            if p >= 0: f = bisect.bisect_right(st, p//2048)-1; r = (f, p-st[f]*2048)
            else:
                p = e.find(k); r = ('exe', p) if p >= 0 else None
            if r: hit.setdefault((r[0], x), []).append((y, r[1]))
    for (f, x), l in hit.items():
        s = (l[1][1]-l[0][1])//max(1, l[1][0]-l[0][0]) if len(l) > 1 else 0
        print('file %s  vram byte x %4d (px16 %4d) y %d-%d  offset 0x%X  stride %d  rows %d' % (f, x, x//2, l[0][0], l[-1][0], l[0][1], s, len(l)))
main()
