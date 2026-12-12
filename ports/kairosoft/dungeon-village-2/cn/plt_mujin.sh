#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
NJ="$B/aarch64-buildroot-linux-gnu-objdump"
L="/mnt/d/wendang/默认项目/dv2-port/mujin/lib/libmain.so"
"$NJ" -d "$L" | grep -E '<(dlopen|dlsym|dlclose|malloc|free|memcpy)@plt>:'
echo "--- head of .plt ---"
"$NJ" -d --start-address=0x890 --stop-address=0x930 "$L" | tail -n +7
