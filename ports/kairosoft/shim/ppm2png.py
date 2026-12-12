import sys, zlib, struct
p = sys.argv[1]
d = open(p, 'rb').read()
i = 0
def tok():
    global i
    while d[i:i+1].isspace(): i += 1
    s = i
    while not d[i:i+1].isspace(): i += 1
    return d[s:i]
tok(); w = int(tok()); h = int(tok()); tok(); i += 1
px = d[i:i+w*h*3]
raw = b''.join(b'\x00' + px[y*w*3:(y+1)*w*3] for y in range(h))
def chunk(t, data):
    c = struct.pack('>I', len(data)) + t + data
    return c + struct.pack('>I', zlib.crc32(t+data) & 0xffffffff)
png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
out = p.replace('.ppm', '.png')
open(out, 'wb').write(png)
print('wrote', out)
