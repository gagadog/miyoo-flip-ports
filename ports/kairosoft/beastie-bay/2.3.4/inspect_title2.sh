#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
NJ="$B/aarch64-buildroot-linux-gnu-objdump"
L="/mnt/d/wendang/默认项目/dv2-port/mujin/app/App/Mujin/arm64/lib/libil2cpp.so"
echo "=== TitleForm..ctor ==="
"$NJ" -d --start-address=0x8A03E4 --stop-address=0x8A0494 "$L" | tail -n +7
echo "=== any store to [x?, #312] in TitleForm range ==="
"$NJ" -d --start-address=0x8A03E4 --stop-address=0x8A5594 "$L" | tail -n +7 | grep -E '\[x[0-9]+, #312\]|\[x[0-9]+, #313\]|\[x[0-9]+, #0x138\]'
