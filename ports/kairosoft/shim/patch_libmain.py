#!/usr/bin/env python3
"""Add the libkairo JNI_OnLoad trampoline to libmain.so.

The original libmain.so exports only JNI_OnLoad; its first instruction is
`str x30, [sp, #-16]!`.  We replace it with `b 0x2000`, add a new PT_LOAD at
vaddr/file offset 0x2000 holding the trampoline (from tramp.bin) and strings.
The trampoline registers libkairo's Java stubs and then executes the original
first instruction and continues at 0x840.
"""
import struct
import sys

libmain = sys.argv[1]
tramp = sys.argv[2]
out = sys.argv[3]

data = bytearray(open(libmain, "rb").read())
blob = open(tramp, "rb").read()

assert len(data) >= 0x1800
assert struct.unpack_from("<I", data, 0x83C)[0] == 0xF81F0FFE, "unexpected JNI_OnLoad first word"

# b 0x2000 from 0x83c: imm26 = (0x2000 - 0x83c) >> 2
struct.pack_into("<I", data, 0x83C, 0x14000000 | ((0x2000 - 0x83C) >> 2))

e_phoff = struct.unpack_from("<Q", data, 0x20)[0]
e_phentsize = struct.unpack_from("<H", data, 0x36)[0]
e_phnum = struct.unpack_from("<H", data, 0x38)[0]
assert e_phentsize == 56 and e_phnum >= 7

# replace GNU_STACK (index 6) with our PT_LOAD
ph = e_phoff + 6 * e_phentsize
assert struct.unpack_from("<I", data, ph)[0] == 0x6474E551, "index 6 is not GNU_STACK"
struct.pack_into("<IIQQQQQQ", data, ph,
                 1,          # PT_LOAD
                 5,          # R | X
                 0x2000,     # p_offset
                 0x2000,     # p_vaddr
                 0x2000,     # p_paddr
                 len(blob),  # p_filesz
                 len(blob),  # p_memsz
                 0x1000)     # p_align

# the file is 0x1800; put the new segment at 0x2000
if len(data) < 0x2000:
    data.extend(b"\0" * (0x2000 - len(data)))
data.extend(blob)

open(out, "wb").write(data)
print(f"patched {out}: JNI_OnLoad -> 0x2000, new PT_LOAD 0x2000 size {len(blob)}")
