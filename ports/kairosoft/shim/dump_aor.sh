#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
LIB="/mnt/d/wendang/默认项目/dv2-port/device-stock/App/DungeonVillage2/arm64/lib/libil2cpp.so"
for a in BD16B0 BBE460 BD1748; do
  s=$((0x$a)); e=$((s+0x18))
  echo "==== $a ===="
  "$B/aarch64-buildroot-linux-gnu-objdump" -d --start-address=$s --stop-address=$e "$LIB" | tail -n +7
done
