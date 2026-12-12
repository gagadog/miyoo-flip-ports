#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
NJ="$B/aarch64-buildroot-linux-gnu-objdump"
L="/mnt/d/wendang/默认项目/dv2-port/mujin237/app/App/Mujin237/arm64/lib/libil2cpp.so"
echo "=== Config..cctor stores near 0x1c/0x6e ==="
"$NJ" -d --start-address=0x1C28720 --stop-address=0x1C28C00 "$L" | tail -n +7 | grep -E '#28\]|#110\]|#111\]|#112\]|LANGUAGE|lsl' | head -40
echo "=== first 80 lines ==="
"$NJ" -d --start-address=0x1C28720 --stop-address=0x1C28900 "$L" | tail -n +7 | head -80
