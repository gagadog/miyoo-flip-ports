import struct
p = r'D:\wendang\默认项目\dv2-port\device-stock\App\DungeonVillage2\arm64\lib\libil2cpp.so'
blob = open(r'D:\wendang\默认项目\dv2-port\shim\exc_log.bin', 'rb').read()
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
    (0x8BB778, bl(0x8BB778, 0x8BB790), 'bl exc_log'),
    (0x8BB77C, bl(0x8BB77C, 0x4827F0), 'bl __cxa_begin_catch'),
    (0x8BB780, bl(0x8BB780, 0x482EC0), 'bl __cxa_end_catch'),
    (0x8BB784, b_(0x8BB784, 0x8BB72C), 'return from OnUpdate'),
]
for off, new, desc in patches:
    old = struct.unpack_from('<I', b, off)[0]
    print('0x%x: %08x -> %08x  %s' % (off, old, new, desc))
    struct.pack_into('<I', b, off, new)
b[0x8BB790:0x8BB790 + len(blob)] = blob
open(p, 'wb').write(b)
print('blob at 0x8bb790, %d bytes' % len(blob))
