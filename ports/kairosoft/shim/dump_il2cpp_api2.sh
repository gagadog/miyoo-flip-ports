#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
LIB="/mnt/d/wendang/默认项目/dv2-port/device-stock/App/DungeonVillage2/arm64/lib/libil2cpp.so"
"$B/aarch64-buildroot-linux-gnu-objdump" -d --start-address=0x516530 --stop-address=0x5165a0 "$LIB" | tail -n +7
echo "=== method_get_name / class_get_name ==="
"$B/aarch64-buildroot-linux-gnu-objdump" -d --start-address=0x515f40 --stop-address=0x515f60 "$LIB" | tail -n +7
"$B/aarch64-buildroot-linux-gnu-objdump" -d --start-address=0x5163e0 --stop-address=0x516400 "$LIB" | tail -n +7
