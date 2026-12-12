#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
NM="$B/aarch64-buildroot-linux-gnu-nm"
NJ="$B/aarch64-buildroot-linux-gnu-objdump"
RD="$B/aarch64-buildroot-linux-gnu-readelf"
L="/mnt/d/wendang/默认项目/dv2-port/mujin237/lib/libmain.so"
echo "=== symbols ==="
"$NM" -D "$L" | grep -i -E 'JNI|OnLoad'
echo "=== program headers ==="
"$RD" -l "$L" | sed -n '1,35p'
echo "=== JNI_OnLoad ==="
"$NJ" -d --start-address=0x4a70 --stop-address=0x4b00 "$L" | tail -n +7
echo "=== plt ==="
"$NJ" -d "$L" | grep -E '<(dlopen|dlsym|dlclose|malloc|free|memcpy)@plt>:'
