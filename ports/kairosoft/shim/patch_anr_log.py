import struct
p = r'D:\wendang\默认项目\dv2-port\device-stock\App\DungeonVillage2\arm64\lib\libil2cpp.so'
blob = bytearray(open(r'D:\wendang\默认项目\dv2-port\shim\anr_log.bin', 'rb').read())
b = bytearray(open(p, 'rb').read())

def bl(pc, tgt):
    off = (tgt - pc) >> 2
    assert -0x2000000 <= off < 0x2000000, off
    return 0x94000000 | (off & 0x3FFFFFF)

def b_(pc, tgt):
    off = (tgt - pc) >> 2
    assert -0x2000000 <= off < 0x2000000, off
    return 0x14000000 | (off & 0x3FFFFFF)

def adr(pc, tgt, rd):
    imm = tgt - pc
    assert -0x100000 <= imm < 0x100000, imm
    immlo = imm & 3
    immhi = (imm >> 2) & 0x7FFFF
    return 0x10000000 | (immlo << 29) | (immhi << 5) | rd

CAVE = 0xBAAD00
# patch the two adr placeholders inside the blob
blob[0x04:0x08] = struct.pack('<I', adr(CAVE + 0x04, 0xBD154C, 10))   # ctor() + 4
blob[0x10:0x14] = struct.pack('<I', adr(CAVE + 0x10, 0xBB691C, 10))   # ctor(string) + 4

patches = [
    (0xBD1548, b_(0xBD1548, CAVE + 0x00), 'ctor() -> wrapper0'),
    (0xBB6918, b_(0xBB6918, CAVE + 0x0C), 'ctor(string) -> wrapper1'),
]
for off, new, desc in patches:
    old = struct.unpack_from('<I', b, off)[0]
    print('0x%x: %08x -> %08x  %s' % (off, old, new, desc))
    struct.pack_into('<I', b, off, new)

b[CAVE:CAVE + len(blob)] = blob
open(p, 'wb').write(b)
print('blob %d bytes at 0x%x' % (len(blob), CAVE))
