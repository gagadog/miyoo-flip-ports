import struct, shutil
work = r'D:\wendang\默认项目\dv2-port\work\libil2cpp.orig.so'
dst = r'D:\wendang\默认项目\dv2-port\device-stock\App\DungeonVillage2\arm64\lib\libil2cpp.so'
shutil.copyfile(work, dst)
b = bytearray(open(dst, 'rb').read())

BASE = 0xAAE1EC
T = {
    'W': 0xAADEE8, 'H': 0xAADE14, 'DPI': 0xAADD40, 'D': 0xAADC64,
    'SD': 0xAADFBC, 'X': 0xAAE098, 'Y': 0xAAE174,
}

def movz_w0(imm, hw=0):
    return 0x52800000 | (hw << 21) | ((imm & 0xFFFF) << 5)

def bl(pc, tgt):
    off = (tgt - pc) >> 2
    assert -0x2000000 <= off < 0x2000000, off
    return 0x94000000 | (off & 0x3FFFFFF)

code = []
def emit(w):
    code.append(w)

emit(0xA9BF7BFD)                                   # stp x29,x30,[sp,#-16]!
emit(movz_w0(640)); emit(bl(BASE + len(code) * 4, T['W']))
emit(movz_w0(480)); emit(bl(BASE + len(code) * 4, T['H']))
emit(movz_w0(320)); emit(bl(BASE + len(code) * 4, T['DPI']))
emit(movz_w0(0x4000, 1)); emit(0x1E270000); emit(bl(BASE + len(code) * 4, T['D']))
emit(bl(BASE + len(code) * 4, T['SD']))
emit(movz_w0(0x43A0, 1)); emit(0x1E270000); emit(bl(BASE + len(code) * 4, T['X']))
emit(bl(BASE + len(code) * 4, T['Y']))
emit(0xA8C17BFD)                                   # ldp x29,x30,[sp],#16
emit(0xD65F03C0)                                   # ret

raw = b''.join(struct.pack('<I', w) for w in code)
b[BASE:BASE + len(raw)] = raw
open(dst, 'wb').write(b)
print('patched', len(raw), 'bytes at', hex(BASE))
print(' '.join(hex(w) for w in code))
