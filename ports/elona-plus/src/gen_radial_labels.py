import os, struct
from PIL import Image, ImageDraw, ImageFont

ROOT = '/mnt/c/Users/wang/AppData/Local/Temp/opencode/elona_linux'
FONT = ROOT + '/launcher/cn.ttf'
if not os.path.exists(FONT):
    FONT = '/mnt/c/Windows/Fonts/msyh.ttc'
CFG = ROOT + '/app/radial.default.cfg'
OUT = ROOT + '/app/radial_labels.bin'

strings = []
for line in open(CFG, encoding='utf-8'):
    line = line.strip()
    if not line or line.startswith('#'):
        continue
    parts = line.split()
    if len(parts) >= 4 and parts[0] in ('L', 'R'):
        label = ' '.join(parts[3:])
        strings.append('%s %s' % (label, parts[2]))
    elif len(parts) >= 4 and parts[0] in ('LD', 'RD'):
        label = ' '.join(parts[3:])
        strings.append('%s %s' % (label, parts[2]))
    elif len(parts) >= 3 and parts[0] in ('R1', 'L2', 'R2'):
        label = ' '.join(parts[2:])
        strings.append('%s %s' % (label, parts[1]))
strings += ['左摇杆轮盘', '右摇杆轮盘', '旋转摇杆选择', 'Y 确认    B 返回',
            '虚拟键盘', 'Y 输入    B 关闭    Start 确认    Select 删除',
            '虚拟键盘', 'Y 输入    B 关闭    Start 确认    Select 删除',
            'Y 确认    B 返回    Start 菜单',
            'R1 行为菜单 z    L2 重复应用 x    R2 角色状态 c']
strings += [chr(c) for c in range(33, 127)]
# de-dup, keep order
seen = set()
uniq = []
for s in strings:
    if s not in seen:
        seen.add(s)
        uniq.append(s)
strings = uniq

font = ImageFont.truetype(FONT, 20)
entries = []
for s in strings:
    bbox = font.getbbox(s)
    w = max(1, bbox[2] - bbox[0] + 2)
    h = max(1, bbox[3] - bbox[1] + 2)
    img = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(img)
    d.text((1 - bbox[0], 1 - bbox[1]), s, font=font, fill=255)
    px = img.load()
    bits = bytearray(w * h)
    for y in range(h):
        for x in range(w):
            bits[y * w + x] = 255 if px[x, y] >= 80 else 0
    entries.append((s, w, h, bytes(bits)))

with open(OUT, 'wb') as f:
    f.write(b'RLB1')
    f.write(struct.pack('<I', len(entries)))
    for s, w, h, bits in entries:
        b = s.encode('utf-8')
        f.write(struct.pack('<HHH', w, h, len(b)))
        f.write(b)
        f.write(bits)

print('wrote', OUT, 'entries', len(entries), 'bytes', os.path.getsize(OUT))
print(strings)
