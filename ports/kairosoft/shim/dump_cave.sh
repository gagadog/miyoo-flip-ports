#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
LIB="/mnt/d/wendang/默认项目/dv2-port/device-stock/App/DungeonVillage2/arm64/lib/libil2cpp.so"
"$B/aarch64-buildroot-linux-gnu-objdump" -d --start-address=0xBAAD00 --stop-address=0xBAADE4 "$LIB" | tail -n +7
echo "=== ctors ==="
"$B/aarch64-buildroot-linux-gnu-objdump" -d --start-address=0xBD1548 --stop-address=0xBD1550 "$LIB" | tail -n +7
"$B/aarch64-buildroot-linux-gnu-objdump" -d --start-address=0xBB6918 --stop-address=0xBB6920 "$LIB" | tail -n +7
