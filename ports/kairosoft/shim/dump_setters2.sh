#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
LIB="/mnt/d/wendang/默认项目/dv2-port/device-stock/App/DungeonVillage2/arm64/lib/libil2cpp.so"
for a in AADEE8 AADE14 AADD40 AADC64 AADF54 AAE030 AAE10C; do
  s=$((0x$a))
  e=$((s+0x80))
  echo "===== setter $a tail ====="
  "$B/aarch64-buildroot-linux-gnu-objdump" -d --start-address=$s --stop-address=$e "$LIB" | tail -n 12
done
