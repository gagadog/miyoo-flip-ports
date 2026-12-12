import struct
p = r'D:\wendang\默认项目\dv2-port\device-stock\App\DungeonVillage2\arm64\lib\libil2cpp.so'
blob = bytearray(open(r'D:\wendang\默认项目\dv2-port\shim\cs_log.bin', 'rb').read())
b = bytearray(open(p, 'rb').read())

def b_(pc, tgt):
    off = (tgt - pc) >> 2
    assert -0x2000000 <= off < 0x2000000, off
    return 0x14000000 | (off & 0x3FFFFFF)

CAVE = 0xAAE700
tgt = 0x71C6C8
pc = CAVE + 0x60
off = (tgt - pc) >> 2
blob[0x60:0x64] = struct.pack('<I', 0x14000000 | (off & 0x3FFFFFF))
old = struct.unpack_from('<I', b, 0x71C6C4)[0]
print('0x71c6c4: %08x -> %08x' % (old, b_(0x71C6C4, CAVE)))
struct.pack_into('<I', b, 0x71C6C4, b_(0x71C6C4, CAVE))
b[CAVE:CAVE + len(blob)] = blob
open(p, 'wb').write(b)
print('cs blob at 0x%x, %d bytes' % (CAVE, len(blob)))
