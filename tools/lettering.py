"""Render the smooth image lettering once and keep it in work/ui as palette-index pictures, so that a build needs no font.

lettering.py [FONT]   FONT = Noto Sans JP variable font (SIL Open Font License)
  lettering-74.png    cafe menu: 58 strips of 144x12 (each drink normal, then highlighted)
  lettering-280.png   "Neoromance Game" card, 144x24
  lettering-281.png   opening credits: 15 strips of 224x32
tools/images.py puts them into the game files. Pixel value = palette index * 17 (4bpp) or the index itself (280).
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gfx, rawimg
from script import ROOT

FONT = r'C:\Windows\Fonts\NotoSansJP-VF.ttf'; K = 8
DRINKS = ['Iced Milk', 'Irish Coffee', 'Apricot Tea', 'Oolong Tea', 'Espresso', 'Orange Juice', 'Cappuccino', 'Cream Soda',
          'Grapefruit Juice', 'Coffee', 'Cola', 'Cocoa', 'Straight Tea', 'Sports Drink', 'Soda Water', 'Tea au Lait', 'Herbal Tea',
          'Fruit Juice', 'Hot Milk', 'Mineral Water', 'Milkshake', 'Milk Tea', 'Lemon Squash', 'Lemon Tea', 'Royal Milk Tea',
          'Sparkling Water', 'Straight Tea', 'Vegetable Juice', 'Green Tea']
CREDITS = [('Julious', 'Show Hayami'), ('Clavis', 'Kaneto Shiozawa'), ('Randy', 'Nobutoshi Hayashi'), ('Lumiale', 'Nobuo Tobita'),
           ('Oscar', 'Kenyu Horiuchi'), ('Marcel', 'Hiro Yuki'), ('Zephel', 'Mitsuo Iwata'), ('Olivie', 'Takehito Koyasu'),
           ('Luva', 'Toshihiko Seki'), ('Dia', 'Atsuko Tanaka'), ('Angelique', 'Yuri Shiratori'), ('Rosalia', 'Kotono Mitsuishi'),
           ('Character Design', 'Kairi Yura'), ('Music', 'Chinatsu Kuzuu'), ('Planning', 'RUBY PARTY')]

def cover(t, w, h, px, weight, base, shear=0.0, track=0.0):
    """Coverage 0..1 of t centred in w x h, baseline at row `base`."""
    f = ImageFont.truetype(FONT, int(px*K)); f.set_variation_by_axes([weight])
    adv = [f.getlength(c)+track*K for c in t]; tw = sum(adv)-track*K; big = Image.new('L', (w*K, h*K)); d = ImageDraw.Draw(big)
    x = (w*K-tw)/2-shear*px*K*0.35
    for c, a in zip(t, adv): d.text((x, base*K), c, font=f, fill=255, anchor='ls'); x += a
    if shear: big = big.transform(big.size, Image.AFFINE, (1, shear, -shear*base*K, 0, 1, 0), Image.BICUBIC)
    return np.array(big, float).reshape(h, K, w, K).mean((1, 3))/255
def shift(a, dx, dy):
    b = np.zeros_like(a); H, W = a.shape; b[max(dy, 0):H+min(dy, 0), max(dx, 0):W+min(dx, 0)] = a[max(-dy, 0):H-max(dy, 0), max(-dx, 0):W-max(dx, 0)]; return b
def spread(a, r):
    out = a.copy(); n = int(np.ceil(r))
    for dy in range(-n, n+1):
        for dx in range(-n, n+1):
            k = r+.5-np.hypot(dx, dy)
            if k > 0: out = np.maximum(out, shift(a, dx, dy)*min(1, k))
    return out
def nearest(rgb, pal, first=1):
    p = np.array(pal, float)[first:15]; return first+((rgb[..., None, :]-p)**2).sum(-1).argmin(-1)

def cafe():
    g = gfx.Gfx(rawimg.data(74)); bg = gfx.rgb(g.pal(g.im[4]['clut']))[g.idx(4)][30:90, 40:140].reshape(-1, 3).mean(0); out = []
    for i, t in enumerate(DRINKS):
        m = np.clip(cover(t, 144, 12, 11, 560, 9, .2, .3)*1.25, 0, 1); s = shift(m, 1, 1)
        for k, ink, dark in ((12+2*i, (197, 164, 115), (57, 24, 16)), (13+2*i, (246, 230, 213), (57, 49, 16))):
            pal = gfx.rgb(g.pal(g.im[k]['clut'])); c = bg*(1-s[..., None])+np.array(dark)*s[..., None]; c = c*(1-m[..., None])+np.array(ink)*m[..., None]
            out.append(np.where(np.maximum(m, s) > .22, nearest(c, pal), 0))
    return np.concatenate(out).astype(np.uint8)*17
def credits():
    d = rawimg.data(281); pal = gfx.rgb(np.frombuffer(d[0x2000:0x2020], '<u2')); out = []
    for a, b in CREDITS:
        m = np.clip(cover(a+'   '+b, 224, 32, 15, 400, 20, 0, 1.1 if len(a+b) < 24 else .5)*1.2, 0, 1); w = np.clip(spread(m, 1.4)*1.4, 0, 1); o = np.clip(spread(m, 2.8)*.7, 0, 1)
        glow = np.maximum(w*246, o*150)[..., None]*np.ones(3); c = glow*(1-m[..., None])+np.array((139, 41, 230))*m[..., None]
        out.append(np.where(glow[..., 0] > 9, nearest(c, pal), 0))
    return np.concatenate(out).astype(np.uint8)*17
def card():
    m = cover('Neoromance Game', 144, 24, 15, 380, 17, 0, .6); return np.select([m > .62, m > .36, m > .16], [15, 1, 2], 0).astype(np.uint8)

if __name__ == '__main__':
    if len(sys.argv) > 1: FONT = sys.argv[1]
    for n, a in ((74, cafe()), (280, card()), (281, credits())):
        Image.fromarray(a).save(os.path.join(ROOT, 'work/ui/lettering-%d.png' % n)); print(n, a.shape)
