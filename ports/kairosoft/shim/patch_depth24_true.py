import struct
p = r'D:\wendang\默认项目\dv2-port\device-stock\App\DungeonVillage2\arm64\lib\libil2cpp.so'
b = bytearray(open(p, 'rb').read())
for off, new, desc in [
    (0xBAACF8, 0x52800020, 'SupportsDepth24 -> mov w0,#1'),
    (0xBAACFC, 0xD65F03C0, 'SupportsDepth24 -> ret'),
]:
    old = struct.unpack_from('<I', b, off)[0]
    print('0x%x: %08x -> %08x  %s' % (off, old, new, desc))
    struct.pack_into('<I', b, off, new)
open(p, 'wb').write(b)
