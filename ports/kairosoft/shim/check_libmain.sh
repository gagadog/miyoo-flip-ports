#!/bin/sh
B="/tmp/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
M="/tmp/dv2-port/device-stock/App/DungeonVillage2/arm64/lib/libmain.so"
"$B/aarch64-buildroot-linux-gnu-readelf" -lW "$M" | sed -n '1,30p'
echo '--- entry ---'
"$B/aarch64-buildroot-linux-gnu-objdump" -d --start-address=0x830 --stop-address=0x860 "$M"
echo '--- new segment ---'
"$B/aarch64-buildroot-linux-gnu-objdump" -d --start-address=0x2000 --stop-address=0x2060 "$M"
