#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
NJ="$B/aarch64-buildroot-linux-gnu-objdump"
L="/mnt/d/wendang/默认项目/dv2-port/mujin237/app/App/Mujin237/arm64/lib/libil2cpp.so"
"$NJ" -d --start-address=0x1C28950 --stop-address=0x1C289B0 "$L" | tail -n +7
