#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
LIB="/mnt/d/wendang/默认项目/dv2-port/device-stock/App/DungeonVillage2/arm64/lib/libil2cpp.so"
"$B/aarch64-buildroot-linux-gnu-objdump" -d --start-address=0xBA7BB0 --stop-address=0xBA7E78 "$LIB" | tail -n +7
echo "=== GetAppHeight ==="
"$B/aarch64-buildroot-linux-gnu-objdump" -d --start-address=0xBA775C --stop-address=0xBA78E0 "$LIB" | tail -n +7
