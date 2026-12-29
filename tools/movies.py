"""Movies of X2.DAT: movies.py list | movies.py extract   (needs ffmpeg for the sound)
list     find the 41 STR clips on the original disc -> work/ui/movies.json (clip, first and last+1 sector, frames)
extract  raw clips (2352-byte sectors) and 16 kHz mono sound -> work/source/movies/NN.str, NN.wav (local only)"""
import json, os, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from script import ROOT
S = 2352; FIRST = 41816; END = 274433
SRC = os.path.join(ROOT, 'Angelique Duet (Japan).bin'); INV = os.path.join(ROOT, 'work/ui/movies.json'); OUT = os.path.join(ROOT, 'work/source/movies')
def inventory(): return json.load(open(INV))
def scan():
    f = open(SRC, 'rb'); f.seek(FIRST*S); mv = []; prev = None; n = FIRST
    while n < END:
        d = f.read(min(2000, END-n)*S)
        for k in range(len(d)//S):
            h = d[k*S+16:k*S+48]; video = h[8:12] == b'\x60\x01\x01\x80'
            if video:
                fr, = struct.unpack_from('<I', h, 16)
                if prev is None or fr < prev: mv.append(dict(clip=len(mv), start=n+k, end=n+k+1, frames=fr))
                prev = fr; mv[-1]['frames'] = fr
            if mv and (video or h[2] & 0x04): mv[-1]['end'] = n+k+1       # last video or sound sector
        n += len(d)//S
    return mv
def clip(m):
    with open(SRC, 'rb') as f: f.seek(m['start']*S); return f.read((m['end']-m['start'])*S)
def extract(m):
    p = os.path.join(OUT, '%02d' % m['clip'])
    with open(p+'.str', 'wb') as f: f.write(clip(m))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-nostdin', '-i', p+'.str', '-vn', '-ac', '1', '-ar', '16000', p+'.wav'], check=True)
if __name__ == '__main__':
    if sys.argv[1] == 'list':
        mv = scan(); open(INV, 'w', newline='\n').write('[\n'+',\n'.join(json.dumps(m) for m in mv)+'\n]\n'); print(len(mv), 'clips', sum(m['frames'] for m in mv), 'frames')
    else:
        os.makedirs(OUT, exist_ok=True)
        with ThreadPoolExecutor(4) as x: list(x.map(extract, inventory()))
        print('extracted', len(inventory()))
