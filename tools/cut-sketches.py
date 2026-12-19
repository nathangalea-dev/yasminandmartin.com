"""Cut the two sketches out of the reference image as cream line art on a transparent ground (no image library needed)."""
import zlib, struct, sys, pathlib
src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
d = src.read_bytes(); assert d[:8] == b'\x89PNG\r\n\x1a\n'
pos, idat = 8, b''
while pos < len(d):
    n, typ = struct.unpack('>I4s', d[pos:pos+8]); body = d[pos+8:pos+8+n]; pos += 12 + n
    if typ == b'IHDR': W, H, bits, ctype, _, _, inter = struct.unpack('>IIBBBBB', body)
    elif typ == b'IDAT': idat += body
assert bits == 8 and inter == 0 and ctype in (2, 6), (bits, ctype, inter)
bpp = 3 if ctype == 2 else 4
raw = zlib.decompress(idat); stride = W * bpp
rows, prev = [], bytearray(stride)
for y in range(H):
    f = raw[y*(stride+1)]; cur = bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)])
    for i in range(stride):
        a = cur[i-bpp] if i >= bpp else 0; b = prev[i]; c = prev[i-bpp] if i >= bpp else 0
        if f == 1: cur[i] = (cur[i] + a) & 255
        elif f == 2: cur[i] = (cur[i] + b) & 255
        elif f == 3: cur[i] = (cur[i] + ((a + b) >> 1)) & 255
        elif f == 4:
            p = a + b - c; pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
            cur[i] = (cur[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
    rows.append(cur); prev = cur
def lum(x, y):
    r, g, b = rows[y][x*bpp:x*bpp+3]; return (r*299 + g*587 + b*114) / 1000
bg = sorted(lum(x, y) for y in range(460, 500) for x in range(20, 120))[2000]
print('size', W, H, 'background', round(bg, 1))
def cut(name, x0, y0, x1, y1, feather=14):
    w, h = x1-x0, y1-y0; data = bytearray()
    for y in range(h):
        data.append(0)
        for x in range(w):
            a = (lum(x0+x, y0+y) - bg - 9) / (205 - bg)
            a = max(0.0, min(1.0, a)) ** 0.85
            e = min(x, y, w-1-x, h-1-y)
            if e < feather: a *= e / feather
            data += bytes((238, 220, 200, int(a*255 + .5)))
    def chunk(t, b): return struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(bytes(data), 9)) + chunk(b'IEND', b'')
    (out / name).write_bytes(png); print(name, w, h, len(png))
cut('chapel.png', 8, 62, 648, 462)
cut('palazzo.png', 8, 1000, 648, 1392)
