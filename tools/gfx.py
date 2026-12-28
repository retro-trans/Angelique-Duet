"""Image containers (X0 files 42-152).

Header: u16 nclut, u16 nimg, u16 0, u32 clut data, u32 pixel data, u32 end.
CLUT records (8 bytes from offset 20): u8 mode (0 = 16 colours, 1 = 256), u16 x, u16 y, 3 bytes.
Image records (20 bytes): u8 kind, u8 mode, u16 page x, u16 page y, u8 u, u8 v, u16 w, u16 h, u16 clut x, u16 clut y, u32 0.
Pixel data follows in record order, 4bpp or 8bpp.

  gfx.py list FILE | gfx.py sheet FILE OUT.png | gfx.py png FILE INDEX OUT.png
"""
import struct, sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawimg

def rgb(v):
    v = np.asarray(v).astype(int)
    return np.stack([(v & 31)*255//31, (v >> 5 & 31)*255//31, (v >> 10 & 31)*255//31], -1).astype(np.uint8)

class Gfx:
    def __init__(s, b):
        s.b = bytearray(b); s.nc, s.ni = struct.unpack_from('<HH', b); s.clut, s.pix, s.end = struct.unpack_from('<III', b, 6)
        s.cl = {}; o = s.clut
        for i in range(s.nc):
            m = b[20+8*i]; xy = struct.unpack_from('<HH', b, 21+8*i); n = 256 if m else 16
            s.cl[xy] = (o, n); o += 2*n
        s.clend = o; s.im = []; p = 20+8*s.nc; o = s.pix
        for i in range(s.ni):
            q = p+20*i; m = b[q+1]; px, py = struct.unpack_from('<HH', b, q+2); u, v = b[q+6], b[q+7]
            w, h, cx, cy = struct.unpack_from('<HHHH', b, q+8)
            n = w*h if m else (w//2)*h
            s.im.append(dict(i=i, bpp8=m, page=(px, py), uv=(u, v), w=w, h=h, clut=(cx, cy), off=o, n=n)); o += n
        s.pixend = o
    def pal(s, c):
        o, n = s.cl[c]; return np.frombuffer(bytes(s.b[o:o+2*n]), '<u2')
    def idx(s, i):
        r = s.im[i]; a = np.frombuffer(bytes(s.b[r['off']:r['off']+r['n']]), np.uint8)
        if not r['bpp8']: a = np.stack([a & 15, a >> 4], 1).reshape(-1)
        return a.reshape(r['h'], r['w']).copy()
    def put(s, i, a):
        r = s.im[i]; a = np.asarray(a, np.uint8); assert a.shape == (r['h'], r['w']); f = a.reshape(-1)
        if not r['bpp8']: assert f.max() < 16; f = f[0::2] | f[1::2] << 4
        s.b[r['off']:r['off']+r['n']] = f.tobytes()
    def image(s, i):
        r = s.im[i]; c = r['clut'] if r['clut'] in s.cl else list(s.cl)[0]
        p = s.pal(c); a = s.idx(i); return Image.fromarray(rgb(p)[np.minimum(a, len(p)-1)])

def sheet(g, W=1400):
    x = y = rh = 0; out = Image.new('RGB', (W, 4000), (255, 0, 90))
    for r in g.im:
        if x+r['w'] > W: x = 0; y += rh+3; rh = 0
        out.paste(g.image(r['i']), (x, y)); r['at'] = (x, y); x += r['w']+3; rh = max(rh, r['h'])
    return out.crop((0, 0, W, y+rh))

if __name__ == '__main__':
    g = Gfx(rawimg.data(int(sys.argv[2])))
    if sys.argv[1] == 'list':
        print('cluts', g.nc, 'end %X clut end %X; pixels %X-%X' % (g.end, g.clend, g.pix, g.pixend))
        for r in g.im: print(r)
    elif sys.argv[1] == 'sheet': sheet(g).save(sys.argv[3])
    else: g.image(int(sys.argv[3])).save(sys.argv[4])
