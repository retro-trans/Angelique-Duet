"""Redraw the Japanese image text in English.

images.edits() -> {file id: new bytes}; `python tools/images.py OUT_DIR` writes before/after sheets.
All art is changed in place: same sizes, palettes and VRAM positions as the original.
"""
import sys, os, json, struct, random
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gfx, rawimg
from script import ROOT

def load(n):
    d = json.load(open(os.path.join(ROOT, 'work/ui', n))); return {c: (a, [r.ljust(12, '0')[:12] for r in rows]) for c, (a, rows) in d['glyphs'].items()}
F12, F8 = load('font-12.json'), load('font-8.json')

def width(s, f=F12, sp=0): return sum(f[c][0]+sp for c in s)-1-sp
def mask(s, f=F12, sp=0):
    m = np.zeros((14, width(s, f, sp)+14), bool); x = 0
    for c in s:
        a, rows = f[c]
        for y, r in enumerate(rows):
            for i, b in enumerate(r):
                if b == '1': m[y, x+i] = True
        x += a+sp
    ys = np.where(m.any(1))[0]; return m[:, :max(np.where(m.any(0))[0])+1]
def text(a, x, y, s, fill, shadow=None, outline=None, f=F12, sp=0, center=None):
    """Draw s with its cell top at y; x = left edge, or centre of [x, center)."""
    m = mask(s, f, sp); h, w = m.shape
    if center is not None: x = x+(center-x-w+1)//2
    ys, xs = np.where(m); H, W = a.shape
    def put(dx, dy, v):
        for q, p in zip(ys, xs):
            Y, X = y+q+dy, x+p+dx
            if 0 <= Y < H and 0 <= X < W: a[Y, X] = v
    if outline is not None:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1): put(dx, dy, outline)
    if shadow is not None:
        for d in ((1, 0), (0, 1), (1, 1)): put(d[0], d[1], shadow)
    if callable(fill):
        for q, p in zip(ys, xs): a[y+q, x+p] = fill(y+q)
    else: put(0, 0, fill)
    return x, w
def near(pal, c):
    p = gfx.rgb(pal).astype(int); return int(np.argmin(((p-np.array(c))**2).sum(1)))
def heal(a, box, bad, seed=1):
    """Replace flagged pixels in box with a random clean pixel from the smallest neighbourhood that has some."""
    rnd = random.Random(seed); x0, y0, x1, y1 = box; out = a.copy()
    for y in range(y0, y1):
        for x in range(x0, x1):
            if not bad[y, x]: continue
            for r in range(1, 12):
                c = [(v, u) for v in range(max(y0, y-r), min(y1, y+r+1)) for u in range(max(x0, x-r), min(x1, x+r+1)) if not bad[v, u]]
                if len(c) >= 4: v, u = rnd.choice(c); out[y, x] = a[v, u]; break
    a[:] = out

# ---- name entry ----------------------------------------------------------------------------------------------------
KEYS1 = ['ABCDEabcde01234', 'FGHIJfghij56789', "KLMNOklmno.,!?'", 'PQRSTpqrst-&+*/', 'UVWXYuvwxy():;"', 'Z    z    #=<>~']
KEYS2 = [r[5:10]+r[:5]+r[10:] for r in KEYS1]
def key_grid(a, x0, y0, keys, ink, blue, edge):
    for r in range(6):
        for c in range(15):
            x = x0+c*13+(c//5)*19; y = y0+24*r
            if y+13 > a.shape[0]+1: continue
            k = keys[r][c]; a[y:y+12, x:x+12] = blue
            if k == ' ': a[y+8, x+2:x+10] = ink; a[y+6:y+8, x+2] = ink; a[y+6:y+8, x+9] = ink
            else: text(a, x, y, k, ink, center=x+12)
def name_entry(b):
    g = gfx.Gfx(b)
    a = g.idx(0); key_grid(a, 44, 92, KEYS1, 1, 51, 73); tabs = (('ABC', 84), ('abc', 136), ('OK', 188)); src = g.idx(0)
    # dim tabs in the background picture: clear the lettering, then draw with the original light and dark tones
    for t, x in tabs:
        box = a[59:73, x+6:x+26]; p = gfx.rgb(g.pal(g.im[0]['clut']))[box].astype(int).sum(2)
        dark = near(g.pal(g.im[0]['clut']), (33, 16, 33)); box[:] = dark
        text(a, x, 60, t, near(g.pal(g.im[0]['clut']), (180, 180, 180)), outline=near(g.pal(g.im[0]['clut']), (8, 8, 8)), center=x+32)
    g.put(0, a)
    a = g.idx(1); key_grid(a, 0, 0, KEYS2, 1, 51, 73); g.put(1, a)
    for i, (t, x) in zip((2, 3, 4), tabs): tab(g, i, t)
    return bytes(g.b)
def tab(g, i, t):
    a = g.idx(i); a[4:15, 6:26] = 3; text(a, 0, 4, t, 13, outline=2, center=32); g.put(i, a)

# ---- signs and blood types --------------------------------------------------------------------------------------------
SIGN12 = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo', 'Libra', 'Scorpio', 'Sagitt.', 'Capri.', 'Aqua.', 'Pisces']
SIGN3 = ['Ari.', 'Tau.', 'Gem.', 'Can.', 'Leo', 'Vir.', 'Lib.', 'Sco.', 'Sag.', 'Cap.', 'Aqu.', 'Pis.']
def badge(a, x, y, w, h, t, ink, dark, f):
    for r in range(y, y+h): a[r, x:x+w] = a[r, x-1+0] if False else a[r, x]
    text(a, x, y+(h-12)//2-(0 if f is F12 else 0), t, ink, shadow=dark, center=x+w, f=f)
def signs(b):
    g = gfx.Gfx(b); a = g.idx(0)
    for i in range(12):
        x, y = 35+44*(i % 6), 129+60*(i//6); badge(a, x, y, 30, 14, SIGN12[i], 11, 219, F8)
    pal = g.pal(g.im[0]['clut']); x = 188
    a[59:73, x+6:x+26] = near(pal, (33, 16, 33)); text(a, x, 60, 'OK', near(pal, (180, 180, 180)), outline=near(pal, (8, 8, 8)), center=x+32); g.put(0, a)
    for i in range(24):
        a = g.idx(2+i); badge(a, 1, 33, 30, 14, SIGN12[i//2], 255, 0, F8); g.put(2+i, a)
    tab(g, 32, 'OK')
    for i, t in ((38, 'My sign is'), (39, 'My blood type:'), (40, 'Sign'), (41, 'Blood type')):
        a = g.idx(i); a[:] = 0; text(a, 0, 1, t, 1); g.put(i, a)
    return bytes(g.b)

# ---- data cards -------------------------------------------------------------------------------------------------------
def lum(g, a): return gfx.rgb(g.pal(g.im[0]['clut']))[a].astype(int)
def wipe(g, a, box, lo=95, hi=205):
    c = lum(g, a); s = c.sum(2)//3; bad = (s < lo) | (s > hi) | ((c[..., 0]-c[..., 2] > 45) & (s < 110)); m = bad.copy()
    m[1:] |= bad[:-1]; m[:, 1:] |= bad[:, :-1]; m[:-1] |= bad[1:]; m[:, :-1] |= bad[:, 1:]; heal(a, box, m)
def card_badges(g, first):
    for i in range(12):
        a = g.idx(first+i); badge(a, 1, 1, 30, 14, SIGN3[i], 15, 0, F8); g.put(first+i, a)
def map_text(g, a, W, B):
    """'State' on the small map; overlay sprite 52 (at 140,186) has the lettering cut out of it."""
    old = np.isin(a, (W, 8, 9, B)); old[:199] = False; old[215:] = False; old[:, :130] = False; old[:, 192:] = False
    heal(a, (130, 196, 192, 217), grow(old, 1)); before = a.copy(); text(a, 130, 201, 'Current', W, outline=B, center=192)
    new = a != before; s = g.idx(52); H, L = s.shape; o = old[186:186+H, 140:140+L]; n = new[186:186+H, 140:140+L]
    s[o] = 1; s[n] = 0; g.put(52, s)
def cards(b, n):
    g = gfx.Gfx(b); a = g.idx(0); p = g.pal(g.im[0]['clut']); W = near(p, (255, 255, 255)); K = near(p, (24, 16, 16)); B = near(p, (99, 49, 33))
    def lab(box, t, f=F8, out=None):
        wipe(g, a, box); x0, y0, x1, y1 = box; kw = dict(outline=out) if out is not None else dict(shadow=K)
        text(a, x0, y0+(y1-y0-12)//2, t, W, f=f, center=x1, **kw)
    # the first label is too dense to heal: take the clean panel beside it
    if n == 62: a[56:72, 21:59] = a[56:72, 62:100]
    if n == 64: a[74:87, 25:67] = np.concatenate([a[74:87, 74:111], a[74:87, 105:110]], 1)
    if n == 62: lab((21, 57, 59, 69), 'Intimacy'); lab((21, 73, 59, 85), 'Compat.')
    if n == 63:
        lab((6, 24, 122, 40), 'Gets Along With', F12, B); lab((198, 24, 314, 40), "Doesn't Get Along", F12, B)
        for x in (29, 250):
            for y, t in ((49, 'Intimacy'), (85, 'Compat.'), (149, 'Intimacy'), (185, 'Compat.')): lab((x, y, x+41, y+14), t, F8, B)
    if n == 64:
        lab((25, 74, 67, 87), 'Intimacy'); lab((25, 90, 67, 103), 'Compat.')
        for x in (78, 201): lab((x, 184, x+42, 197), 'People'); lab((x, 200, x+42, 213), 'Left')
    if n == 64: map_text(g, a, W, B)
    card_badges(g, 1); g.put(0, a); return bytes(g.b)

# ---- title, menu buttons, extras ---------------------------------------------------------------------------------------
def logo(g, i):
    im = np.array(Image.open(os.path.join(ROOT, 'work/ui/title-logo.png'))).astype(int); p = gfx.rgb(g.pal(g.im[i]['clut'])).astype(int)
    raw = g.pal(g.im[i]['clut']); ok = [k for k in range(1, len(raw)) if raw[k]]; q = p[ok]; out = np.zeros(im.shape[:2], np.uint8)
    for y in range(im.shape[0]):
        for x in range(im.shape[1]):
            if im[y, x, 3] >= 112: out[y, x] = ok[int(((q-im[y, x, :3])**2).sum(1).argmin())]
    g.put(i, out)
def flat_button(g, i, box, t, fill, ink, dark):
    a = g.idx(i); x0, y0, x1, y1 = box; a[y0:y1, x0:x1] = fill
    text(a, x0, y0+(y1-y0-13)//2, t, ink, shadow=dark, center=x1); g.put(i, a)
def title(b): g = gfx.Gfx(b); logo(g, 2); return bytes(g.b)
def menu(b):
    g = gfx.Gfx(b); logo(g, 1)
    for i, t in ((2, 'New Game'), (3, 'Continue'), (4, 'Extras')): flat_button(g, i, (12, 11, 84, 25), t, 7, 13, 1)
    return bytes(g.b)
def extras(b):
    g = gfx.Gfx(b)
    for i, t in ((2, 'Opening'), (3, 'Pictures'), (4, 'Movies')): flat_button(g, i, (4, 9, 60, 23), t, 4, 1, 5)
    return bytes(g.b)

# ---- continent status --------------------------------------------------------------------------------------------------
def grow(m, n):
    for _ in range(n):
        k = m.copy(); k[1:] |= m[:-1]; k[:-1] |= m[1:]; k[:, 1:] |= m[:, :-1]; k[:, :-1] |= m[:, 1:]; m = k
    return m
def continent(b):
    g = gfx.Gfx(b); a = g.idx(0); p = g.pal(g.im[0]['clut']); s = lum(g, a).sum(2)//3
    dark = near(p, (41, 41, 49)); light = near(p, (255, 246, 205))
    for box, t in (((112, 18, 208, 37), 'State of the Continent'), ((49, 47, 97, 64), 'Current Number'), ((220, 47, 278, 64), "People's Wishes")):
        m = np.zeros(a.shape, bool); x0, y0, x1, y1 = box; m[y0:y1, x0:x1] = s[y0:y1, x0:x1] < 125; heal(a, (x0-3, y0-3, x1+3, y1+3), grow(m, 2))
        if t[0] == 'S': text(a, x0-40, y0+3, t, light, outline=dark, center=x1+40)
        else: text(a, x0+1, y0+2, t, light, outline=dark)
    for i, t in enumerate(('Light', 'Darkness', 'Wind', 'Water', 'Fire', 'Green', 'Steel', 'Dreams', 'Earth')):
        cx, y0 = 64+95*(i % 3), 70+51*(i//3); m = np.zeros(a.shape, bool)
        m[y0:y0+17, cx-10:cx+10] = np.isin(a[y0:y0+17, cx-10:cx+10], (1, 39, 23, 33, 79)); heal(a, (cx-24, y0, cx+24, y0+17), grow(m, 1))
        text(a, cx-40, y0+2, t, light, outline=1, center=cx+40)
    g.put(0, a); return bytes(g.b)

# ---- shared UI strip: file 0, 4bpp, 832-byte rows; page 704 starts at pixel 896, page 832 at pixel 1408 ------------------
PLACES = [('My Room', 0, 128, 48), ("Rival's Room", 48, 128, 72), ('Sanctuary', 120, 128, 60), ('Royal Institute', 0, 144, 84),
          ('Fortune-Telling Hall', 64, 160, 116), ('Park', 84, 144, 32), ('Forest Lake', 116, 144, 68)]
CAKE = [('Butter', 112, 112), ('Sugar', 112, 128), ('Eggs', 112, 144), ('Flour', 112, 160), ('B. Powder', 168, 112), ('Honey', 168, 128), ('Milk', 168, 144)]
DAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
def strip(b):
    b = bytearray(b); a = np.frombuffer(bytes(b[:832*256]), np.uint8); a = np.stack([a & 15, a >> 4], 1).reshape(256, 1664).copy()
    P, Q = a[:, 896:1152], a[:, 1408:1664]
    P[128:160, :] = 0
    ramp = [7, 7, 6, 5, 4, 3, 1, 2, 3, 4, 5, 6, 7, 7, 7, 7]
    for t, u, v, w in PLACES+[('Closed', 200, 128, 48)]: text(P, u, v+2, t, lambda y, v=v: ramp[(y-v) & 15], outline=8, center=u+w)
    for i, t in enumerate(DAYS):
        u, v = 48+16*(i % 5), 96+16*(i//5); P[v:v+16, u:u+16] = 0
        text(P, u, v+1, t, lambda y, v=v: [3, 3, 3, 3, 1, 1, 2, 2, 1, 3, 3, 4, 4, 4, 4, 4][(y-v) & 15], outline=8, center=u+16, f=F8, sp=-1 if 0 else 0)
    Q[112:158, 112:224] = 0; Q[160:176, 112:166] = 0; Q[176:192, 104:208] = 0
    for t, u, v in CAKE: text(Q, u+1, v+1, t, 2, outline=1)
    text(Q, 104, 177, 'Ingredients Needed', 2, outline=1, center=208)
    # population counter: the 8x8 kanji for "people" becomes a small person
    P[112:120, 80:88] = [[int(c, 16) for c in r] for r in ('08888000', '08338000', '08118000', '88228800', '81221800', '83333800', '84444800', '88888800')]
    # date plate (80x24 at u 48, v 64): "Day" left of the number, divider 3 px further left so that three-letter weekdays fit.
    # exestr.py moves the digits (+14) and the weekday (-3) to match.
    day = P[64:88, 48:128]; old = day.copy(); day[8:17, 34:51] = 6; day[:, 51:55] = old[:, 54:58]; day[:, 55:58] = old[:, 58:61]
    day[:, 58:60] = old[:, 59:61]
    text(P, 58, 70, 'Day', lambda y: [3, 3, 3, 3, 1, 1, 2, 2, 1, 3, 3, 4, 4, 4, 4, 4][(y-69) & 15], outline=8, center=73, f=F8)
    f = a.reshape(-1); b[:832*256] = (f[0::2] | f[1::2] << 4).tobytes(); return bytes(b)

# ---- smooth lettering kept as pictures (tools/lettering.py) ------------------------------------------------------------
def lettering(n): return np.array(Image.open(os.path.join(ROOT, 'work/ui/lettering-%d.png' % n)))
def cafe(b):
    """Drink names on the cafe menu: images 12-69, 144x12, normal and highlighted in turn."""
    g = gfx.Gfx(b); a = lettering(74)//17
    for i in range(58): g.put(12+i, a[12*i:12*i+12])
    return bytes(g.b)
def brand(b): b = bytearray(b); b[:144*24] = lettering(280).tobytes(); return bytes(b)
def opening_credits(b):
    """16 picture palettes, 15 credit palettes (0x2000), 15 credits of 224x32 in 4bpp (0x21E0), 16 thumbnails."""
    b = bytearray(b); f = (lettering(281)//17).reshape(-1); b[0x21E0:0x21E0+len(f)//2] = (f[0::2] | f[1::2] << 4).tobytes(); return bytes(b)

ALL = {0: strip, 74: cafe, 280: brand, 281: opening_credits, 65: continent, 67: name_entry, 68: signs, 62: lambda b: cards(b, 62), 63: lambda b: cards(b, 63),
       64: lambda b: cards(b, 64), 81: title, 82: menu, 83: extras}
def edits(): return {f: fn(rawimg.data(f)) for f, fn in ALL.items()}
if __name__ == '__main__':
    out = sys.argv[1]
    for f, b in edits().items():
        if f in (280, 281): continue
        if f: gfx.sheet(gfx.Gfx(b)).save(os.path.join(out, 'new%d.png' % f))
        else: rawimg.render(b, 4, 1664).crop((896, 0, 1664, 256)).save(os.path.join(out, 'new0.png'))
