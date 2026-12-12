import struct, shutil
p = r'D:\wendang\默认项目\dv2-port\device-stock\App\DungeonVillage2\arm64\lib\libil2cpp.so'
orig = r'D:\wendang\默认项目\dv2-port\work\libil2cpp.orig.so'
shutil.copyfile(orig, p)
b = bytearray(open(p, 'rb').read())

def movz_w0(imm, hw=0):
    return 0x52800000 | (hw << 21) | ((imm & 0xFFFF) << 5)

def bl(pc, tgt):
    off = (tgt - pc) >> 2
    assert -0x2000000 <= off < 0x2000000, off
    return 0x94000000 | (off & 0x3FFFFFF)

def b_(pc, tgt):
    off = (tgt - pc) >> 2
    assert -0x2000000 <= off < 0x2000000, off
    return 0x14000000 | (off & 0x3FFFFFF)

# 1) DisplayMetrics.Update -> setters (same as patch_update.py)
BASE = 0xAAE1EC
T = {'W': 0xAADEE8, 'H': 0xAADE14, 'DPI': 0xAADD40, 'D': 0xAADC64,
     'SD': 0xAADFBC, 'X': 0xAAE098, 'Y': 0xAAE174}
code = []
def emit(w): code.append(w)
emit(0xA9BF7BFD)
emit(movz_w0(640)); emit(bl(BASE + len(code) * 4, T['W']))
emit(movz_w0(480)); emit(bl(BASE + len(code) * 4, T['H']))
emit(movz_w0(320)); emit(bl(BASE + len(code) * 4, T['DPI']))
emit(movz_w0(0x4000, 1)); emit(0x1E270000); emit(bl(BASE + len(code) * 4, T['D']))
emit(bl(BASE + len(code) * 4, T['SD']))
emit(movz_w0(0x43A0, 1)); emit(0x1E270000); emit(bl(BASE + len(code) * 4, T['X']))
emit(bl(BASE + len(code) * 4, T['Y']))
emit(0xA8C17BFD)
emit(0xD65F03C0)
raw = b''.join(struct.pack('<I', w) for w in code)
b[BASE:BASE + len(raw)] = raw

# 2) SupportsDepth24 lambda: ignore the Java string result
patches = [
    (0xBB2DF8, 0xD503201F, 'nop null-ref raise'),
    (0xBB2E18, 0x52800000, 'String.IndexOf -> mov w0,#0'),
    # 3) force the generic catch clause to be skipped -> exception goes to outer handler
    (0x8BB8DC, b_(0x8BB8DC, 0x8BC544), 'generic catch -> rethrow to caller'),
    # 4) Config..cctor: LANDSCAPE_GAME = true (a 240x240 canvas becomes 320x240 -> 640x480)
    (0xB5C3D8, 0x39013509, 'Config.LANDSCAPE_GAME -> true'),
]
for off, new, desc in patches:
    old = struct.unpack_from('<I', b, off)[0]
    print('0x%x: %08x -> %08x  %s' % (off, old, new, desc))
    struct.pack_into('<I', b, off, new)

open(p, 'wb').write(b)
print('written')
