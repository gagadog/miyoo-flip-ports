#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
NJ="$B/aarch64-buildroot-linux-gnu-objdump"
L="/mnt/d/wendang/默认项目/dv2-port/cn/lib/libil2cpp.so"
for spec in "DisplayMetrics.Update 0x1952F7C 0x1953100" "SupportsDepth24 0x198A604 0x198A75C" "GetScaleRatio 0x1987FBC 0x1988100" "_getScaleRatio 0x1988334 0x1988500" "_getScaleRatioRun 0x198864C 0x1988788"; do
  set -- $spec
  echo "===== $1 $2 .. $3 ====="
  "$NJ" -d --start-address=$2 --stop-address=$3 "$L" | tail -n +7
done
