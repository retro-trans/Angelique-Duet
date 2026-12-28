"""Make and check the distributable patch: patch.py [VERSION]
Writes work/output/Angelique-Duet-English-vVERSION.xdelta (VCDIFF, source copies + new sectors, window checksums), then decodes it
with a separate reader against the original and compares the SHA-1 with the built disc. Standard xdelta3 / Delta Patcher can apply it."""
import hashlib, io, json, os, struct, sys
from zlib import adler32
from script import ROOT
import build
S = 2352; W = 1024*S
def num(v):
    p = [v & 127]
    while v >= 128: v >>= 7; p.append(v & 127 | 128)
    return bytes(reversed(p))
def encode(a, b):
    out = bytearray(b'\xd6\xc3\xc4\0\0'); f, g = open(a, 'rb'), open(b, 'rb'); start = 0
    while True:
        x, y = f.read(W), g.read(W)
        if not y: return bytes(out)
        assert len(x) == len(y); data = bytearray(); ins = bytearray(); adr = bytearray(); k = 0; n = len(y)
        same = lambda o: x[o:o+S] == y[o:o+S]
        while k < n:
            j = k; q = same(k)
            while j < n and same(j) == q: j += S
            if q: ins += b'\x13'+num(j-k); adr += num(k)              # COPY mode 0, size follows; address inside the source window
            else: ins += b'\x01'+num(j-k); data += y[k:j]             # ADD, size follows
            k = j
        d = num(n)+b'\0'+num(len(data))+num(len(ins))+num(len(adr))+struct.pack('>I', adler32(y) & 0xffffffff)+data+ins+adr
        out += b'\x05'+num(n)+num(start)+num(len(d))+d; start += n
def decode(patch, a):
    """Yields target windows; reads only what the format says (RFC 3284 default code table subset + adler32 windows)."""
    p = io.BytesIO(patch); assert p.read(5) == b'\xd6\xc3\xc4\0\0'; f = open(a, 'rb')
    def rn(s):
        v = 0
        while True:
            c = s.read(1)[0]; v = v << 7 | c & 127
            if c < 128: return v
    while True:
        w = p.read(1)
        if not w: return
        assert w == b'\x05'; n = rn(p); o = rn(p); f.seek(o); src = f.read(n); body = io.BytesIO(p.read(rn(p))); size = rn(body); assert body.read(1) == b'\0'
        ld, li, la = rn(body), rn(body), rn(body); ck, = struct.unpack('>I', body.read(4)); D, I, A = (io.BytesIO(body.read(z)) for z in (ld, li, la)); out = bytearray()
        while len(out) < size:
            c = I.read(1)[0]
            if c == 1: out += D.read(rn(I))
            elif c == 0x13: m = rn(I); q = rn(A); assert q+m <= n; out += src[q:q+m]
            else: raise ValueError(c)
        assert len(out) == size and adler32(out) & 0xffffffff == ck and not body.read(1); yield bytes(out)
def sha(p):
    h = hashlib.sha1()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 24), b''): h.update(b)
    return h.hexdigest()
def main(ver='0.1.0'):
    t = os.path.join(ROOT, 'work/output/Angelique Duet (English v%s).bin' % ver); o = os.path.join(ROOT, 'work/output/Angelique-Duet-English-v%s.xdelta' % ver)
    assert sha(build.SRC) == 'efbc3822d8f37443e6aca3832ccb68c49bbd99fc', 'wrong source disc'
    open(o, 'wb').write(encode(build.SRC, t)); h = hashlib.sha1()
    for b in decode(open(o, 'rb').read(), build.SRC): h.update(b)
    want = sha(t); print(os.path.basename(o), os.path.getsize(o), 'bytes; disc', want, 'decoded', 'identical' if h.hexdigest() == want else 'DIFFERENT'); return h.hexdigest() != want
if __name__ == '__main__': sys.exit(main(*sys.argv[1:]))
