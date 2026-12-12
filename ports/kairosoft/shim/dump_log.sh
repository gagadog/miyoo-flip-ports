#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
LIB="/mnt/d/wendang/默认项目/dv2-port/device-stock/App/DungeonVillage2/arm64/lib/libil2cpp.so"
for r in B607EC:0x150 B60968:0x1E4 B60B48:0x1A4 B60D58:0xA0; do
  a=${r%%:*}; l=${r##*:}
  s=$((0x$a)); e=$((s+l))
  echo "===== $a ====="
  "$B/aarch64-buildroot-linux-gnu-objdump" -d --start-address=$s --stop-address=$e "$LIB" | tail -n +7
done
