#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
NJ="$B/aarch64-buildroot-linux-gnu-objdump"
L="/mnt/d/wendang/默认项目/dv2-port/mujin/app/App/Mujin/arm64/lib/libil2cpp.so"
"$NJ" -d --start-address=0x115BEA0 --stop-address=0x115BF40 "$L" | tail -n +7
