import struct
p = r'D:\wendang\默认项目\dv2-port\device-stock\App\DungeonVillage2\arm64\lib\libil2cpp.so'
b = bytearray(open(p, 'rb').read())

def enc_b(pc, tgt):
    off = (tgt - pc) >> 2
    assert -0x2000000 <= off < 0x2000000, off
    return 0x14000000 | (off & 0x3FFFFFF)

patches = [
    (0x51F340, 0xD10083FF, 'restore NRE raiser prologue'),
    (0x8BB778, 0xAA0003F8, 'landing pad: mov x24,x0'),
    (0x8BB77C, enc_b(0x8BB77C, 0x8BC5E4), 'landing pad: b _Unwind_Resume path'),
]
for off, new, desc in patches:
    old = struct.unpack_from('<I', b, off)[0]
    print('0x%x: %08x -> %08x  %s' % (off, old, new, desc))
    struct.pack_into('<I', b, off, new)
open(p, 'wb').write(b)
print('written')
