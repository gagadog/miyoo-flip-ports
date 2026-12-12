#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
NJ="$B/aarch64-buildroot-linux-gnu-objdump"
L="/mnt/d/wendang/默认项目/dv2-port/work/libil2cpp.orig.so"
echo "===== Config.Create 0xB59E40 ====="
"$NJ" -d --start-address=0xB59E40 --stop-address=0xB5A444 "$L" | tail -n +7 | grep -E 'strb|str |#0x4[cdef]|#0x5[def]|adrp|bl ' | head -120
echo "===== Config.Init 0xB5A5F0 (first 300) ====="
"$NJ" -d --start-address=0xB5A5F0 --stop-address=0xB5BF34 "$L" | tail -n +7 | grep -E 'strb|#0x4[cdef]|#0x5[def]|bl ' | head -160
echo "===== Config..cctor 0xB5C264 ====="
"$NJ" -d --start-address=0xB5C264 --stop-address=0xB5C400 "$L" | tail -n +7 | head -120
