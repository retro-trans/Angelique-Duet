"""Drive the private DuckStation session and collect frames.
play.py OUT.png STEP [STEP ...]   STEP = duck.py act arguments joined by commas, e.g. circle:100,wait:2000 ; NxSTEP repeats it; '!' first = fast-forward.
Every step's frame is also kept at full size as work/build/frames/NN.png (1-based), for tools/shots.py."""
import subprocess, sys, shutil, re, os, glob
from PIL import Image
D = r'E:\Emu\DuckStationAI\duck.py'; L = r'E:\Emu\DuckStationAI\latest.png'
out = sys.argv[1]; steps = []
for s in sys.argv[2:]:
    m = re.match(r'(\d+)x(.*)', s); steps += [m.group(2)]*int(m.group(1)) if m else [s]
fr = []; F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../work/build/frames'); os.makedirs(F, exist_ok=True)
for x in glob.glob(F+'/*.png'): os.remove(x)
for s in steps:
    a = ['--fast'] if s[0] == '!' else []
    r = subprocess.run(['py', '-3.11', D, 'act']+a+s.lstrip('!').split(','), capture_output=True, text=True)
    if r.returncode: print(s, r.stderr[-300:], r.stdout[-300:]); break
    shutil.copyfile(L, F+'/%02d.png' % (len(fr)+1)); fr.append(Image.open(L).convert('RGB').resize((400, 300)))
if len(fr) == 1: Image.open(L).convert('RGB').resize((1280, 960), 0).save(out); sys.exit()      # one step: full size
import numpy as np
from PIL import ImageDraw
keep = []                                                     # frames that repeat the previous one are left off the sheet
for i, f in enumerate(fr, 1):
    if keep and (np.abs(np.asarray(f, int)-np.asarray(keep[-1][1], int)).max(2) > 40).mean() < 0.004: continue
    keep.append((i, f))
k = len(keep); n = min(k, 2) if k in (1, 2, 4) else 3 if k < 13 else 4; o = Image.new('RGB', (400*n, 300*((k+n-1)//n))); g = ImageDraw.Draw(o)
for j, (i, f) in enumerate(keep): x, y = j % n*400, j//n*300; o.paste(f, (x, y)); g.rectangle((x, y, x+16, y+11), fill=(0, 0, 0)); g.text((x+2, y), str(i), fill=(255, 255, 0))
o.save(out)
