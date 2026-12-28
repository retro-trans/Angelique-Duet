"""Archive frames of the last play.py run in the playtest gallery.
shots.py STAGE ROUTE N=SCREEN[|NOTE[|BUG|RESULT]] ...   (N = frame number on the contact sheet)
Run folder and build name come from work/playtests/current.json {"run": ..., "build": ...}."""
import json, os, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G = os.path.expanduser('~/.claude/skills/playtest-retro-trans-game/scripts/gallery.py')
c = json.load(open(os.path.join(R, 'work/playtests/current.json'))); stage, route = sys.argv[1:3]
for a in sys.argv[3:]:
    n, s = a.split('=', 1); x = s.split('|')
    cmd = ['py', '-3.11', G, os.path.join(R, 'work/playtests', c['run']), 'add', os.path.join(R, 'work/build/frames/%02d.png' % int(n)), '--stage', stage, '--screen', x[0], '--build', c['build'], '--route', route]
    if len(x) > 1 and x[1]: cmd += ['--note', x[1]]
    if len(x) > 3: cmd += ['--bug', x[2], '--result', x[3]]
    r = subprocess.run(cmd, capture_output=True, text=True); print((r.stdout or r.stderr).strip().split('\n')[-1][:120])
