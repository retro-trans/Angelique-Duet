"""Render raw 4/8/16-bpp game image data: rawimg.py FILE BPP WIDTH OUT [OFFSET [HEIGHT]]"""
import sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import filescan
def data(i):
    d, s, z = filescan.load(); return d[s[i]*2048:(s[i]+z[i])*2048]
def render(b, bpp, w, h=None):
    a = np.frombuffer(b, np.uint8)
    if bpp == 4: a = np.stack([a & 15, a >> 4], 1).reshape(-1)*17
    if bpp == 16:
        v = np.frombuffer(b[:len(b)//2*2], '<u2'); a = np.stack([(v & 31) << 3, (v >> 5 & 31) << 3, (v >> 10 & 31) << 3], 1).astype(np.uint8)
        n = len(a)//w; return Image.fromarray(a[:n*w].reshape(n, w, 3)[:h])
    n = len(a)//w; return Image.fromarray(a[:n*w].reshape(n, w)[:h])
if __name__ == '__main__':
    f, bpp, w, out = sys.argv[1:5]; o = int(sys.argv[5], 0) if len(sys.argv) > 5 else 0
    render(data(int(f))[o:], int(bpp), int(w), int(sys.argv[6]) if len(sys.argv) > 6 else None).save(out)
