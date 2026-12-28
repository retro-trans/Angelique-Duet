"""List X0.DAT game files 0-297 with size, first words and a guess at the format."""
import struct, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import script
def load():
    d = open(os.path.join(script.ROOT, 'work/source/files/X0.DAT'), 'rb').read()
    z = script.sizes(); s = script.starts(z)
    return d, s, z
if __name__ == '__main__':
    d, s, z = load(); base = 0
    for i in range(298):
        b = d[s[i]*2048:(s[i]+z[i])*2048]
        tims = [m for m in range(0, len(b)-8, 4) if b[m:m+4] == b'\x10\0\0\0' and b[m+4:m+8] in (b'\x08\0\0\0', b'\x09\0\0\0', b'\x02\0\0\0')]
        if 153 <= i <= 230: continue
        print(i, len(b), ' '.join('%08X' % w for w in struct.unpack('<6I', b[:24])) if b else '-', 'tim', len(tims), tims[:3])
