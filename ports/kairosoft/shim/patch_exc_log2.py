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
    (0x8BB778, 0x7100043F, 'cmp w1,#1'),
    (0x8BB77C, b_(0x8BB77C, 0x8BB790), 'b.ne cleanup -> _Unwind_Resume'),
    (0x8BB780, bl(0x8BB780, 0x8BB7A0), 'bl exc_log'),
    (0x8BB784, bl(0x8BB784, 0x4827F0), 'bl __cxa_begin_catch'),
    (0x8BB788, bl(0x8BB788, 0x482EC0), 'bl __cxa_end_catch'),
    (0x8BB78C, b_(0x8BB78C, 0x8BB72C), 'return from OnUpdate'),
    (0x8BB790, bl(0x8BB790, 0x482C90), 'bl _Unwind_Resume (x0 = exception object)'),
    (0x8BB794, 0xD503201F, 'nop'),
    (0x8BB798, 0xD503201F, 'nop'),
    (0x8BB79C, 0xD503201F, 'nop'),
]
for off, new, desc in patches:
    old = struct.unpack_from('<I', b, off)[0]
    print('0x%x: %08x -> %08x  %s' % (off, old, new, desc))
    struct.pack_into('<I', b, off, new)
b[0x8BB7A0:0x8BB7A0 + len(blob)] = blob
open(p, 'wb').write(b)
print('blob at 0x8bb7a0, %d bytes' % len(blob))
