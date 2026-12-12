import struct
p = r'D:\wendang\默认项目\dv2-port\device-stock\App\DungeonVillage2\arm64\lib\libil2cpp.so'
b = bytearray(open(p, 'rb').read())
old = struct.unpack_from('<I', b, 0x71E1F0)[0]
new = 0xA9BD57F6  # stp x22, x21, [sp, #-48]!
print('0x71e1f0: %08x -> %08x' % (old, new))
struct.pack_into('<I', b, 0x71E1F0, new)
open(p, 'wb').write(b)
