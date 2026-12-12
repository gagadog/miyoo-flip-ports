#!/usr/bin/env python3
"""Make ua_host call a library's JNI_OnLoad even when it was preloaded.

ua_host scans lib/*.so at startup to build its DllImport map; that native load
does not call JNI_OnLoad. Later System.loadLibrary("fmod") finds the library
"already loaded" and skips JNI_OnLoad too, so FMOD's libfmod never sees the
JavaVM and FMOD.Studio.System.create fails with ERR_INTERNAL.

load_library(): `cbz x23, 0x32000` (x23 = had) -> unconditional `b 0x32000`.
"""
import struct
import sys

path = sys.argv[1]
data = bytearray(open(path, "rb").read())

shoff = struct.unpack_from("<Q", data, 0x28)[0]
shentsize = struct.unpack_from("<H", data, 0x3A)[0]
shnum = struct.unpack_from("<H", data, 0x3C)[0]
secs = [struct.unpack_from("<IIQQQQIIQQ", data, shoff + i * shentsize) for i in range(shnum)]


def file_off(va):
    for s in secs:
        if s[3] <= va < s[3] + s[5]:
            return s[4] + (va - s[3])
    return None


VA = 0x31F5C
OLD = 0xB4000537  # cbz x23, #0x32000
NEW = 0x14000029  # b #0x32000

off = file_off(VA)
if off is None:
    raise SystemExit("vaddr not mapped")
word = struct.unpack_from("<I", data, off)[0]
if word != OLD:
    raise SystemExit(f"unexpected word at {VA:#x}: {word:#x} (already patched?)")
struct.pack_into("<I", data, off, NEW)
open(path, "wb").write(data)
print(f"patched {path}: {VA:#x} {OLD:#x} -> {NEW:#x} (JNI_OnLoad on preloaded libs)")
