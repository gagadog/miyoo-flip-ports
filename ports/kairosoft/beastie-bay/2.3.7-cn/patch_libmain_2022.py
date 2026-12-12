"""Patch a Unity 2022.3 libmain.so (JNI_OnLoad VA 0x4a70, text LOAD
offset 0xa1c/vaddr 0x4a1c) with the libkairo trampoline."""
import struct, sys

libmain, tramp, out = sys.argv[1:4]
jni_va = int(sys.argv[4], 0) if len(sys.argv) > 4 else 0x4A70
seg_va = int(sys.argv[5], 0) if len(sys.argv) > 5 else 0x4000
data = bytearray(open(libmain, 'rb').read())
blob = open(tramp, 'rb').read()

# text LOAD: find the PT_LOAD whose file range contains the JNI_OnLoad file offset?
# We know this libmain's text LOAD is offset 0xa1c/vaddr 0x4a1c; derive delta from
# the two PT_LOADs (the second LOAD is the executable one).
e_phoff = struct.unpack_from('<Q', data, 0x20)[0]
e_phentsize = struct.unpack_from('<H', data, 0x36)[0]
e_phnum = struct.unpack_from('<H', data, 0x38)[0]
assert e_phentsize == 56
text_off = text_va = None
stack_i = None
for i in range(e_phnum):
    ph = e_phoff + i * e_phentsize
    typ, flags = struct.unpack_from('<II', data, ph)
    off, va, pa, fs, ms, al = struct.unpack_from('<QQQQQQ', data, ph + 8)
    if typ == 1 and (flags & 1) and (flags & 4):   # PF_X
        text_off, text_va = off, va
    if typ == 0x6474E551:
        stack_i = i
assert text_off is not None and stack_i is not None, (text_off, stack_i)
delta = text_va - text_off
jni_off = jni_va - delta
print('text off/va', hex(text_off), hex(text_va), 'delta', hex(delta), 'jni_off', hex(jni_off))

old = struct.unpack_from('<I', data, jni_off)[0]
assert old == 0xF81F0FFE, 'unexpected first word %08x' % old
# b seg_va from jni_va
b_off = seg_va - jni_va
assert -0x8000000 <= b_off < 0x8000000
struct.pack_into('<I', data, jni_off, 0x14000000 | ((b_off >> 2) & 0x3FFFFFF))

ph = e_phoff + stack_i * e_phentsize
struct.pack_into('<IIQQQQQQ', data, ph, 1, 5, seg_va, seg_va, seg_va, len(blob), len(blob), 0x1000)
if len(data) < seg_va:
    data.extend(b'\0' * (seg_va - len(data)))
data.extend(blob)
open(out, 'wb').write(data)
print('patched', out, 'JNI_OnLoad VA', hex(jni_va), 'off', hex(jni_off), '->', hex(seg_va), 'blob', len(blob))
