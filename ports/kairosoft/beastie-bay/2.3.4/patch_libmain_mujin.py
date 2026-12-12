"""Patch the Unity 2021.3 libmain.so with the libkairo JNI_OnLoad trampoline.
JNI_OnLoad is at 0x96c (first instruction str x30,[sp,#-16]!).  We add a
PT_LOAD at vaddr/file offset 0x4000 holding tramp_mujin.bin and branch there.
"""
import struct, sys, os

libmain = sys.argv[1]
tramp = sys.argv[2]
out = sys.argv[3]
jni = int(sys.argv[4], 0) if len(sys.argv) > 4 else 0x96C
seg = int(sys.argv[5], 0) if len(sys.argv) > 5 else 0x4000

data = bytearray(open(libmain, 'rb').read())
blob = open(tramp, 'rb').read()

old = struct.unpack_from('<I', data, jni)[0]
assert old == 0xF81F0FFE, 'unexpected JNI_OnLoad first word: %08x' % old

# b seg from jni
off = seg - jni
assert -0x8000000 <= off < 0x8000000, off
struct.pack_into('<I', data, jni, 0x14000000 | ((off >> 2) & 0x3FFFFFF))

e_phoff = struct.unpack_from('<Q', data, 0x20)[0]
e_phentsize = struct.unpack_from('<H', data, 0x36)[0]
e_phnum = struct.unpack_from('<H', data, 0x38)[0]
assert e_phentsize == 56

# find GNU_STACK and replace it with our PT_LOAD
stack_i = None
for i in range(e_phnum):
    ph = e_phoff + i * e_phentsize
    if struct.unpack_from('<I', data, ph)[0] == 0x6474E551:
        stack_i = i
        break
assert stack_i is not None, 'no GNU_STACK'
ph = e_phoff + stack_i * e_phentsize
struct.pack_into('<IIQQQQQQ', data, ph,
                 1,          # PT_LOAD
                 5,          # R | X
                 seg, seg, seg,
                 len(blob), len(blob),
                 0x1000)

if len(data) < seg:
    data.extend(b'\0' * (seg - len(data)))
data.extend(blob)
open(out, 'wb').write(data)
print('patched %s: JNI_OnLoad 0x%x -> 0x%x, PT_LOAD %d size %d' % (out, jni, seg, stack_i, len(blob)))
