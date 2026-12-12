#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
LIB="/mnt/d/wendang/默认项目/dv2-port/device-stock/App/DungeonVillage2/arm64/lib/libil2cpp.so"
"$B/aarch64-buildroot-linux-gnu-objdump" -d "$LIB" 2>/dev/null | grep -E '<__cxa_(rethrow|begin_catch|end_catch)@plt>' | head -10
echo "=== dynsym ==="
"$B/aarch64-buildroot-linux-gnu-nm" -D "$LIB" | grep cxa | head
