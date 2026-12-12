import struct
p = r'D:\wendang\默认项目\dv2-port\device-stock\App\DungeonVillage2\arm64\lib\libil2cpp.so'
b = bytearray(open(p, 'rb').read())
old = struct.unpack_from('<I', b, 0x71C6C4)[0]
new = 0xA9BC5FF8  # stp x24, x23, [sp, #-64]!
print('0x71c6c4: %08x -> %08x' % (old, new))
struct.pack_into('<I', b, 0x71C6C4, new)
open(p, 'wb').write(b)
