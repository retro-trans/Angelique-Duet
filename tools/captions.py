"""English subtitles in the movies: captions.py check | render [CLIP ...] | sheet CLIP ...
Cues: work/translation/en/movies.en.json  {"CLIP": [[first frame, last frame + 1, "line", ("line 2")], ...]}   15 frames per second, from 0
check   format, order, width (inside the TV-safe area) and reading speed
render  draw the cues (white Tahoma Bold 13 with a 2-pixel dark outline, no box) and re-encode only those frames with jPSXdec, each within its original
        sectors -> work/build/captions/NN.str. Unchanged clips are skipped. build.py puts the result on the disc.
sheet   contact sheet of the rendered cues -> work/build/captions/NN.png
Needs ffmpeg, Java and jPSXdec 2.1 (https://github.com/m35/jpsxdec) in work/source/tools/jpsxdec."""
import hashlib, json, os, shutil, struct, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from xml.etree.ElementTree import Element, ElementTree, SubElement
from PIL import Image, ImageDraw, ImageFont
from script import ROOT
import movies
S = 2352; MAGIC = b'\x60\x01\x01\x80'; STYLE = 'tahomabd13-outline2-full'
CUES = os.path.join(ROOT, 'work/translation/en/movies.en.json'); OUT = os.path.join(ROOT, 'work/build/captions'); JAR = os.path.join(ROOT, 'work/source/tools/jpsxdec/jpsxdec.jar')
FONT = ImageFont.truetype('C:/Windows/Fonts/tahomabd.ttf', 13)
def load(): return {int(k): v for k, v in json.load(open(CUES, encoding='utf-8')).items() if v}
def stamp(cues): return hashlib.sha1((STYLE+json.dumps(cues)).encode()).hexdigest()
def boxes(d, lines): return [d.textbbox((160, y), l, font=FONT, anchor='ms', stroke_width=2) for y, l in zip((205, 221) if len(lines) == 2 else (221,), lines)]
def draw(im, lines):
    d = ImageDraw.Draw(im)
    for y, l in zip((205, 221) if len(lines) == 2 else (221,), lines): d.text((160, y), l, font=FONT, anchor='ms', fill='white', stroke_width=2, stroke_fill=(13, 11, 13))
def check():
    bad = 0; inv = {m['clip']: m for m in movies.inventory()}; d = ImageDraw.Draw(Image.new('RGB', (320, 240))); n = fr = 0
    for c, cues in sorted(load().items()):
        prev = 0
        for q in cues:
            a, b, L = q[0], q[1], q[2:]; e = []; n += 1; fr += b-a
            if not prev <= a < b <= inv[c]['frames']: e.append('bad range')
            if not 1 <= len(L) <= 2 or any(not l or not all(32 <= ord(x) < 127 for x in l) for l in L): e.append('bad text')
            for x0, y0, x1, y1 in boxes(d, L):
                if x0 < 12 or x1 > 308: e.append('too wide by %d' % max(12-x0, x1-308))
            sec = (b-a)/15.; cps = len(' '.join(L))/sec
            if cps > 20: e.append('fast: %.0f characters a second' % cps)
            if sec < .6: e.append('short: %.1f s' % sec)
            if e: bad += 1; print('%02d %d-%d' % (c, a, b), e, ' / '.join(L))
            prev = b
    print(len(load()), 'movies', n, 'cues', fr, 'frames;', bad, 'to look at'); return bad
def header(raw, k): return struct.unpack_from('<HHII', raw, k*S+28)
def compare(old, new, frames):
    """Only video sectors of the wanted frames may differ, and only in the picture data and its size fields. Returns changed sector numbers."""
    assert len(old) == len(new); hit = set(); ch = []
    for k in range(len(old)//S):
        a = old[k*S:k*S+S]; b = new[k*S:k*S+S]
        if a == b: continue
        assert a[24:28] == MAGIC and not a[18] & 0x20, 'non-video sector %d changed' % k
        n, cnt, f, size = header(new, k); assert f-1 in frames, 'frame %d changed' % f
        assert a[:36] == b[:36] and a[40:44] == b[40:44] and a[46:48] == b[46:48] and a[50:56] == b[50:56] and 0 < size <= cnt*2016, 'header of sector %d' % k
        hit.add(f-1); ch.append(k)
    assert hit == frames, 'frames not encoded: %s' % sorted(frames-hit)[:9]; return ch
def render(c, cues, m):
    p = os.path.join(OUT, '%02d' % c); st = stamp(cues)
    if os.path.exists(p+'.str') and os.path.exists(p+'.stamp') and open(p+'.stamp').read() == st: return c, 'unchanged'
    raw = movies.clip(m); frames = {f for q in cues for f in range(q[0], q[1])}
    with tempfile.TemporaryDirectory(dir=OUT) as t:
        src = os.path.join(t, 'a.str'); new = os.path.join(t, 'b.str'); idx = os.path.join(t, 'a.idx'); open(src, 'wb').write(raw); shutil.copyfile(src, new)
        sel = '+'.join('between(n\\,%d\\,%d)' % (q[0], q[1]-1) for q in cues)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-nostdin', '-threads', '1', '-i', src, '-vf', 'select='+sel, '-fps_mode', 'passthrough', '-start_number', '0', '-compression_level', '1', os.path.join(t, '%05d.png')], check=True)
        plan = Element('str-replace', version='0.3'); k = 0
        for q in cues:
            for f in range(q[0], q[1]):
                n = os.path.join(t, '%05d.png' % k); im = Image.open(n).convert('RGB'); assert im.size == (320, 240); draw(im, q[2:]); im.save(n, compress_level=1); k += 1
                SubElement(plan, 'replace', frame=str(f)).text = n
        assert not os.path.exists(os.path.join(t, '%05d.png' % k)); x = os.path.join(t, 'r.xml'); ElementTree(plan).write(x, encoding='utf-8', xml_declaration=True)
        for a in (['-f', src, '-x', idx], ['-x', idx, '-f', new, '-i', '0', '-replaceframes', x]):
            r = subprocess.run(['java', '-Xmx600m', '-jar', JAR]+a, cwd=t, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            if r.returncode: raise RuntimeError(r.stdout.decode('utf-8', 'replace')[-800:])
        b = open(new, 'rb').read(); ch = compare(raw, b, frames); open(p+'.str', 'wb').write(b); open(p+'.stamp', 'w').write(st)
    return c, '%d cues, %d frames, %d sectors' % (len(cues), len(frames), len(ch))
def rendered():
    """For build.py: (first sector on disc, raw clip) of every movie with subtitles; stops if a render is missing or old."""
    if not os.path.exists(CUES): return
    inv = {m['clip']: m for m in movies.inventory()}
    for c, cues in sorted(load().items()):
        p = os.path.join(OUT, '%02d' % c)
        if not os.path.exists(p+'.stamp') or open(p+'.stamp').read() != stamp(cues): sys.exit('movie %02d: run tools/captions.py render first' % c)
        yield inv[c]['start'], open(p+'.str', 'rb').read(), {f for q in cues for f in range(q[0], q[1])}
def sheet(c):
    cues = load()[c]; p = os.path.join(OUT, '%02d' % c); sel = '+'.join('eq(n\\,%d)' % ((q[0]+q[1])//2) for q in cues)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-nostdin', '-i', p+'.str', '-vf', 'select=%s,tile=4x%d' % (sel, (len(cues)+3)//4), '-frames:v', '1', p+'.png'], check=True); print(p+'.png')
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); inv = {m['clip']: m for m in movies.inventory()}; a = sys.argv[1]; want = [int(x) for x in sys.argv[2:]] or sorted(load())
    if a == 'check': sys.exit(1 if check() else 0)
    if a == 'sheet': [sheet(c) for c in want]
    if a == 'render':
        with ThreadPoolExecutor(6) as x:
            for r in x.map(lambda c: render(c, load()[c], inv[c]), want): print('%02d' % r[0], r[1], flush=True)
