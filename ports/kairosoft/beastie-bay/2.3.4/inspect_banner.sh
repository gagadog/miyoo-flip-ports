#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
NJ="$B/aarch64-buildroot-linux-gnu-objdump"
L="/mnt/d/wendang/默认项目/dv2-port/mujin/app/App/Mujin/arm64/lib/libil2cpp.so"
echo "=== Visible 0x7C70FC ==="
"$NJ" -d --start-address=0x7C70FC --stop-address=0x7C7154 "$L" | tail -n +7
echo "=== Load 0x7C7154 ==="
"$NJ" -d --start-address=0x7C7154 --stop-address=0x7C7790 "$L" | tail -n +7 | head -80
echo "=== ctor 0x7C6904 ==="
"$NJ" -d --start-address=0x7C6904 --stop-address=0x7C6A50 "$L" | tail -n +7 | head -60
