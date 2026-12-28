"""Mode2/2352 disc helpers: ISO9660 walk, file extraction, sector EDC/ECC re-encoding."""
import struct, sys, os, json
RAW = 2352

def _luts():
    f = [0]*256; b = [0]*256; e = [0]*256
    for i in range(256):
        j = ((i << 1) ^ (0x11D if i & 0x80 else 0)) & 0x1FF
        f[i] = j & 0xFF; b[i ^ (j & 0xFF)] = i
        c = i
        for _ in range(8): c = (c >> 1) ^ (0xD8018001 if c & 1 else 0)
        e[i] = c
    return f, b, e
F_LUT, B_LUT, E_LUT = _luts()

def edc(data):
    c = 0
    for x in data: c = (c >> 8) ^ E_LUT[(c ^ x) & 0xFF]
    return c

def _ecc_block(src, major, minor, mmul, minc):
    size = major*minor; out = bytearray(major*2)
    for m in range(major):
        idx = (m >> 1)*mmul + (m & 1); a = b = 0
        for _ in range(minor):
            t = src[idx]; idx += minc
            if idx >= size: idx -= size
            a ^= t; b ^= t; a = F_LUT[a]
        a = B_LUT[F_LUT[a] ^ b]
        out[m] = a; out[m+major] = a ^ b
    return out

def encode_form1(sec):
    """Recompute EDC/ECC of a raw Mode2 Form1 sector (bytearray of 2352)."""
    sec[0x818:0x81C] = struct.pack('<I', edc(sec[0x10:0x818]))
    s = bytearray(sec[0x0C:]); s[0:4] = b'\0\0\0\0'      # header counts as zero in mode 2
    p = _ecc_block(s, 86, 24, 2, 86); s[0x81C-0x0C:0x81C-0x0C+172] = p
    q = _ecc_block(s, 52, 43, 86, 88)
    sec[0x81C:0x81C+172] = p; sec[0x8C8:0x8C8+104] = q
    return sec

class Disc:
    def __init__(self, path, mode='rb'):
        self.f = open(path, mode); self.f.seek(0, 2); self.n = self.f.tell()//RAW
    def raw(self, lba, n=1):
        self.f.seek(lba*RAW); return self.f.read(n*RAW)
    def form2(self, lba): return bool(self.raw(lba)[0x12] & 0x20)
    def read(self, lba, size):
        n = (size+2047)//2048; r = self.raw(lba, n)
        return b''.join(r[i*RAW+24:i*RAW+24+2048] for i in range(n))[:size]
    def save(self, lba, size, path):
        with open(path, 'wb') as g:                         # in 1 MB pieces: 32-bit Python cannot hold the movie file twice
            for k in range(0, size, 512*2048): g.write(self.read(lba+k//2048, min(size-k, 512*2048)))
    def write_sector(self, lba, data):
        s = bytearray(self.raw(lba)); assert not s[0x12] & 0x20, 'form2 sector %d' % lba
        s[24:24+2048] = data.ljust(2048, b'\0'); encode_form1(s)
        self.f.seek(lba*RAW); self.f.write(s)
    def walk(self):
        pvd = self.read(16, 2048); lba, = struct.unpack_from('<I', pvd, 156+2); size, = struct.unpack_from('<I', pvd, 156+10)
        out = []
        def rec(lba, size, prefix):
            d = self.read(lba, size); p = 0
            while p < size:
                l = d[p]
                if not l: p = (p//2048+1)*2048; continue
                e = d[p:p+l]; nl = e[32]; nm = e[33:33+nl]
                if nm not in (b'\0', b'\1'):
                    n = nm.decode('ascii').split(';')[0]
                    x, = struct.unpack_from('<I', e, 2); s, = struct.unpack_from('<I', e, 10)
                    if e[25] & 2: rec(x, s, prefix+n+'/')
                    else: out.append(dict(name=prefix+n, lba=x, size=s, dirent=[lba+p//2048, p % 2048]))
                p += l
        rec(lba, size, ''); return out

if __name__ == '__main__':
    d = Disc(sys.argv[1]); files = d.walk(); print('sectors', d.n)
    if len(sys.argv) > 2:
        for x in files:
            x['form2'] = d.form2(x['lba'])
            p = os.path.join(sys.argv[2], x['name']); os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
            if not x['form2']: d.save(x['lba'], x['size'], p)
        json.dump(files, open(os.path.join(sys.argv[2], '_index.json'), 'w'), indent=1)
    for x in sorted(files, key=lambda x: x['lba']): print(x['lba'], x['size'], x['name'], 'F2' if x.get('form2') else '')
