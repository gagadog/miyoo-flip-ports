#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
NJ="$B/aarch64-buildroot-linux-gnu-objdump"
L="/mnt/d/wendang/默认项目/dv2-port/work/libil2cpp.orig.so"
for spec in "Create 0xB59E40 0xB5A444" "Init 0xB5A5F0 0xB5BF34"; do
  set -- $spec
  echo "===== Config.$1 $2..$3 : strb ====="
  "$NJ" -d --start-address=$2 --stop-address=$3 "$L" | tail -n +7 | grep -E 'strb' | head -120
done
