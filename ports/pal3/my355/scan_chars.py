# -*- coding: utf-8 -*-
# Scan PAL3 CPK files for GBK-encoded CJK text and report character usage.
# Text runs of >=2 CJK chars are used to filter compressed-data noise.
import os, sys, collections

ROOT = '/mnt/d/pal3pkg/PAL3/Sword and Fairy 3'
paths = []
bd = os.path.join(ROOT, 'basedata', 'basedata.cpk')
if os.path.exists(bd):
    paths.append(bd)
scene = os.path.join(ROOT, 'scene')
if os.path.isdir(scene):
    for fn in sorted(os.listdir(scene)):
        if fn.lower().endswith('.cpk'):
            paths.append(os.path.join(scene, fn))

def is_cjk(ch):
    o = ord(ch)
    return (0x4E00 <= o <= 0x9FFF) or (0x3400 <= o <= 0x4DBF)

freq = collections.Counter()
runs = collections.Counter()
run_chars = set()

for path in paths:
    try:
        data = open(path, 'rb').read()
    except Exception as e:
        print('skip', path, e); continue
    n = len(data)
    i = 0
    cur = []
    def flush():
        if len(cur) >= 2:
            for c in cur:
                run_chars.add(c)
            runs['runs'] += 1
        cur.clear()
    while i < n - 1:
        b1 = data[i]; b2 = data[i+1]
        if 0x81 <= b1 <= 0xFE and 0x40 <= b2 <= 0xFE and b2 != 0x7F:
            try:
                s = bytes((b1, b2)).decode('gbk')
            except Exception:
                s = None
            if s and len(s) == 1 and (is_cjk(s) or s in '，。！？、；：“”‘’（）《》…—·'):
                freq[s] += 1
                if is_cjk(s):
                    cur.append(s)
                else:
                    flush()
                i += 2
                continue
        flush()
        i += 1
    flush()
    print('scanned', os.path.basename(path), n)

print('unique cjk', sum(1 for c in freq if is_cjk(c)))
print('run chars', len(run_chars))
# threshold counts
for t in (1,2,3,5,10):
    print('freq>=%d' % t, sum(1 for c,v in freq.items() if is_cjk(c) and v>=t))
print('top 30', freq.most_common(30))
# save run chars + frequent chars
sel = set(c for c in run_chars if freq[c] >= 2)
for t in (1,2,3):
    s = set(c for c,v in freq.items() if is_cjk(c) and v>=t)
    print('freq', t, 'sample 锹?', '锹' in s, '镐?', '镐' in s, '婧?', '婧' in s)
with open('/mnt/d/pal3pkg/chars_used.txt','w',encoding='utf-8') as f:
    f.write(''.join(sorted(sel)))
print('selected', len(sel))
