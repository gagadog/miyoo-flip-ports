import struct
p = r'D:\wendang\默认项目\dv2-port\device-stock\App\DungeonVillage2\arm64\lib\libil2cpp.so'
blob = bytearray(open(r'D:\wendang\默认项目\dv2-port\shim\anr_log.bin', 'rb').read())
b = bytearray(open(p, 'rb').read())

def b_(pc, tgt):
    off = (tgt - pc) >> 2
    assert -0x2000000 <= off < 0x2000000, off
    return 0x14000000 | (off & 0x3FFFFFF)

def adrp(pc, tgt, rd):
    diff = ((tgt & ~0xFFF) - (pc & ~0xFFF)) >> 12
    assert -0x100000 <= diff < 0x100000, diff
    return 0x90000000 | ((diff & 3) << 29) | (((diff >> 2) & 0x7FFFF) << 5) | rd

def add_imm(tgt, rd):
    return 0x91000000 | ((tgt & 0xFFF) << 10) | (rd << 5) | rd

CAVE = 0xAAE240
hooks = [
    (0xBD1548, 0xBD154C, 'ArgumentNullException()'),
    (0xBB6918, 0xBB691C, 'ArgumentNullException(string)'),
    (0xBD16B0, 0xBD16B4, 'ArgumentOutOfRangeException(string)'),
    (0xBBE460, 0xBBE464, 'ArgumentOutOfRangeException(string,string)'),
    (0xBD1748, 0xBD174C, 'ArgumentOutOfRangeException(string,object,string)'),
]
for i, (entry, resume, desc) in enumerate(hooks):
    off = i * 16
    pc_adrp = CAVE + off + 4
    blob[off + 4:off + 8] = struct.pack('<I', adrp(pc_adrp, resume, 10))
    blob[off + 8:off + 12] = struct.pack('<I', add_imm(resume, 10))
    old = struct.unpack_from('<I', b, entry)[0]
    new = b_(entry, CAVE + off)
    print('0x%x: %08x -> %08x  %s' % (entry, old, new, desc))
    struct.pack_into('<I', b, entry, new)
b[CAVE:CAVE + len(blob)] = blob
open(p, 'wb').write(b)
print('blob %d bytes at 0x%x' % (len(blob), CAVE))
