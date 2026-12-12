import struct
p = r'D:\wendang\默认项目\dv2-port\device-stock\App\DungeonVillage2\arm64\lib\libil2cpp.so'
blob = bytearray(open(r'D:\wendang\默认项目\dv2-port\shim\br_log.bin', 'rb').read())
b = bytearray(open(p, 'rb').read())

def b_(pc, tgt):
    off = (tgt - pc) >> 2
    assert -0x2000000 <= off < 0x2000000, off
    return 0x14000000 | (off & 0x3FFFFFF)

CAVE = 0xAAE780
resume = 0x71E1F4
pc = CAVE + 0x80
off = (resume - pc) >> 2
blob[0x80:0x84] = struct.pack('<I', 0x14000000 | (off & 0x3FFFFFF))
old = struct.unpack_from('<I', b, 0x71E1F0)[0]
print('0x71e1f0: %08x -> %08x' % (old, b_(0x71E1F0, CAVE)))
struct.pack_into('<I', b, 0x71E1F0, b_(0x71E1F0, CAVE))
b[CAVE:CAVE + len(blob)] = blob
open(p, 'wb').write(b)
print('br blob at 0x%x' % CAVE)
