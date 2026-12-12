import struct
p = r'D:\wendang\默认项目\dv2-port\device-stock\App\DungeonVillage2\arm64\lib\libil2cpp.so'
blob = bytearray(open(r'D:\wendang\默认项目\dv2-port\shim\idx_log.bin', 'rb').read())
b = bytearray(open(p, 'rb').read())

def bl(pc, tgt):
    off = (tgt - pc) >> 2
    assert -0x2000000 <= off < 0x2000000, off
    return 0x94000000 | (off & 0x3FFFFFF)

CAVE = 0xAAE500
# tail call placeholder at blob offset 0xC8
tgt = 0xD8AB38
pc = CAVE + 0xC8
off = (tgt - pc) >> 2
blob[0xC8:0xCC] = struct.pack('<I', 0x14000000 | (off & 0x3FFFFFF))
for entry in (0xB96B70, 0xB96B8C):
    old = struct.unpack_from('<I', b, entry)[0]
    new = bl(entry, CAVE)
    print('0x%x: %08x -> %08x' % (entry, old, new))
    struct.pack_into('<I', b, entry, new)
b[CAVE:CAVE + len(blob)] = blob
open(p, 'wb').write(b)
print('idx blob %d at 0x%x' % (len(blob), CAVE))
