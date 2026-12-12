import struct, json, bisect, re, sys

path = sys.argv[1]
d = open(path, 'rb').read()
s = json.load(open(r'C:\Users\wang\AppData\Local\Temp\il2cppdumper\script.json', encoding='utf-8'))
ms = sorted((m['Address'], m['Name']) for m in s['ScriptMethod'])
A = [a for a, _ in ms]

def at(v):
    i = bisect.bisect_right(A, v) - 1
    return ms[i] if i >= 0 else (0, '?')

m = re.search(rb'il2cpp base ([0-9a-f]+)', d)
base = int(m.group(1), 16) if m else 0
print('base', hex(base))

tags = [b'AN0', b'AN1', b'AO2', b'AO3', b'AO4']
i = 0
n = 0
while True:
    best = None
    for t in tags:
        j = d.find(t, i)
        if j >= 0 and (best is None or j < best[0]):
            best = (j, t)
    if not best:
        break
    j, tag = best
    if j + 19 > len(d):
        break
    lr, par = struct.unpack('<QQ', d[j+3:j+19])
    pos = j + 19
    ch = ''
    if tag != b'AN0':
        while pos + 1 < j + 19 + 40 and 0x20 <= d[pos] <= 0x7e and d[pos+1] == 0:
            ch += chr(d[pos]); pos += 2
    chain = d[pos:pos+64]
    print('== %s lr=%x par=%x param=%r chainpos=%d' % (tag.decode(), lr, par, ch, pos))
    for k in range(8):
        c = struct.unpack_from('<Q', chain, k*8)[0]
        if not c or not base:
            continue
        r = c - base
        if not (0 < r < 0x1600000):
            continue
        a, nm = at(r-4)
        print('   #%d %x rva=%x %s +0x%x' % (k, c, r, nm, (r-4)-a))
    n += 1
    i = j + 3
    if n > 6:
        break
print('records', n)
