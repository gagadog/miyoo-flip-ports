#!/usr/bin/env python3
"""Disassemble a raw range of libil2cpp.so (avoids ELF version_r issues)."""
import bisect
import re
import struct
import subprocess
import sys

DUMP = "/mnt/d/wendang/默认项目/ds-port/work/il2cpp/dump.cs"
SO = "/mnt/d/wendang/默认项目/ds-port/work/apk_raw/lib/arm64-v8a/libil2cpp.so"
OBJDUMP = "/home/wang/miyoo-local/aarch64-rk3566/bin/aarch64-buildroot-linux-gnu-objdump"
TMP = "/tmp/ua_method.bin"

target = int(sys.argv[1], 16)
span = int(sys.argv[2], 16) if len(sys.argv) > 2 else 0x400

methods = []
sig = None
with open(DUMP, "r", encoding="utf-8", errors="replace") as f:
    for line in f:
        m = re.search(r"// RVA: 0x([0-9A-Fa-f]+) Offset", line)
        if m:
            sig = m.group(1)
            continue
        if sig and ("{" in line) and ("(" in line):
            methods.append((int(sig, 16), line.strip()))
            sig = None
methods.sort()
rvas = [m[0] for m in methods]
i = bisect.bisect_right(rvas, target)
end = rvas[i] if i < len(rvas) else target + span
size = min(end, target + span) - target
size = (size + 3) & ~3
print("function 0x%x .. 0x%x (%d bytes)" % (target, target + size, size))

with open(SO, "rb") as f:
    f.seek(target)
    data = f.read(size)
open(TMP, "wb").write(data)

out = subprocess.check_output([OBJDUMP, "-D", "-b", "binary", "-m", "aarch64",
                               f"--adjust-vma=0x{target:x}", TMP], text=True)
print(out)

name = {rva: s for rva, s in methods}
print("== call targets")
for line in out.splitlines():
    m = re.search(r"\bbl\s+0x([0-9a-f]+)", line)
    if m:
        t = int(m.group(1), 16)
        print("0x%x -> %s" % (t, name.get(t, "?")))
