"""Bring the running private DuckStation session from power-on to the loaded save: boot.py [SLOT_TO_SAVE_STATE] [--menu]
Recognises the title screen and the main menu by the logo (same art as tools/images.py draws), skips movies with Cross."""
import subprocess, sys, os
import numpy as np
from PIL import Image
D = r'E:\Emu\DuckStationAI\duck.py'; L = r'E:\Emu\DuckStationAI\latest.png'
LOGO = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../work/ui/title-logo.png'))
def act(*a): subprocess.run(['py', '-3.11', D, 'act', *a], capture_output=True, check=True); return np.array(Image.open(L).convert('RGB').resize((320, 240))).astype(int)
def red(f, y0, y1): r = f[y0:y1, 60:260]; return int(((r[..., 0] > 150) & (r[..., 1] < 80) & (r[..., 2] < 90)).sum())
def where(f):
    if f.sum() < 100000: return 'black'
    dark = f[100:130].mean() < 60
    if red(f, 20, 105) > 400 and dark: return 'menu'
    if red(f, 115, 200) > 400: return 'title'
    return 'other'
if __name__ == '__main__':
    seen = 0
    for _ in range(40):
        f = act('wait:500'); w = where(f)
        if w == 'menu': break
        if w == 'title': act('wait:1500', 'start:100', 'wait:1500')
        elif w == 'other': act('cross:80', 'wait:700')
    else: sys.exit('menu not reached')
    print('menu')
    if '--menu' not in sys.argv:
        act('circle:80', 'wait:6500'); [act('circle:80', 'wait:1500') for _ in range(4)]
        subprocess.run(['py', '-3.11', D, 'act', '--fast', 'wait:4000'], capture_output=True); act('wait:300')
    n = [a for a in sys.argv[1:] if a.isdigit()]
    if n: subprocess.run(['py', '-3.11', D, 'save', n[0]], capture_output=True); print('state', n[0])
