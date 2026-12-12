import struct
p = r'D:\wendang\默认项目\dv2-port\device-stock\App\DungeonVillage2\arm64\lib\libil2cpp.so'
b = bytearray(open(p, 'rb').read())

def bl(pc, tgt):
    off = (tgt - pc) >> 2
    assert -0x2000000 <= off < 0x2000000, off
    return 0x94000000 | (off & 0x3FFFFFF)

def b_(pc, tgt):
    off = (tgt - pc) >> 2
    assert -0x2000000 <= off < 0x2000000, off
    return 0x14000000 | (off & 0x3FFFFFF)

patches = [
    (0x8BB778, bl(0x8BB778, 0x4827F0), '__cxa_begin_catch'),
    (0x8BB77C, bl(0x8BB77C, 0x482EC0), '__cxa_end_catch'),
    (0x8BB780, b_(0x8BB780, 0x8BB72C), 'return from OnUpdate'),
]
for off, new, desc in patches:
    old = struct.unpack_from('<I', b, off)[0]
    print('0x%x: %08x -> %08x  %s' % (off, old, new, desc))
    struct.pack_into('<I', b, off, new)
open(p, 'wb').write(b)
print('written')
