#!/usr/bin/env python3
"""Find BL callers of an address in libil2cpp and name them from dump.cs."""
import bisect
import re
import struct
import sys

SO = "/mnt/d/wendang/默认项目/ds-port/work/apk_raw/lib/arm64-v8a/libil2cpp.so"
DUMP = "/mnt/d/wendang/默认项目/ds-port/work/il2cpp/dump.cs"
TARGET = int(sys.argv[1], 16)
LIMIT = 0x4661464

methods = []
sig = None
with open(DUMP, "r", encoding="utf-8", errors="replace") as f:
    for line in f:
        m = re.search(r"// RVA: 0x([0-9A-Fa-f]+) Offset", line)
        if m:
            sig = m.group(1)
            continue
        if sig and "{" in line and "(" in line:
            methods.append((int(sig, 16), line.strip()))
            sig = None
methods.sort()
rvas = [m[0] for m in methods]
names = dict(methods)

with open(SO, "rb") as f:
    data = f.read(LIMIT)

hits = []
for off in range(0, len(data), 4):
    insn = struct.unpack_from("<I", data, off)[0]
    if (insn & 0xFC000000) != 0x94000000:
        continue
    imm = insn & 0x03FFFFFF
    if imm & 0x02000000:
        imm -= 0x04000000
    tgt = off + (imm << 2)
    if tgt == TARGET:
        hits.append(off)

for pc in hits:
    i = bisect.bisect_right(rvas, pc) - 1
    base, name = methods[i] if i >= 0 else (0, "?")
    print("caller 0x%x in 0x%x %s" % (pc, base, name))
print("total", len(hits))
