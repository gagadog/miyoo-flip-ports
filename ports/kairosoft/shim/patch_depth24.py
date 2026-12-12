import struct
p = r'D:\wendang\默认项目\dv2-port\device-stock\App\DungeonVillage2\arm64\lib\libil2cpp.so'
b = bytearray(open(p, 'rb').read())
patches = [
    (0xBB2DF8, 0xD503201F, 'bl null-ref check -> nop'),
    (0xBB2E18, 0x52800000, 'bl String.IndexOf -> mov w0,#0'),
]
for off, new, desc in patches:
    old = struct.unpack_from('<I', b, off)[0]
    print('0x%x: %08x -> %08x  %s' % (off, old, new, desc))
    struct.pack_into('<I', b, off, new)
open(p, 'wb').write(b)
print('written')
