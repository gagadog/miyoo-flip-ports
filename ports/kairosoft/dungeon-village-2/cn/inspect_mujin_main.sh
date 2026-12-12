#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
NM="$B/aarch64-buildroot-linux-gnu-nm"
NJ="$B/aarch64-buildroot-linux-gnu-objdump"
RD="$B/aarch64-buildroot-linux-gnu-readelf"
L="/mnt/d/wendang/默认项目/dv2-port/mujin/lib/libmain.so"
echo "=== symbols ==="
"$NM" -D "$L"
echo "=== program headers ==="
"$RD" -l "$L" | sed -n '1,40p'
echo "=== disasm JNI_OnLoad ==="
A=$("$NM" -D "$L" | awk '/ JNI_OnLoad$/{print "0x"$1}')
echo "addr=$A"
"$NJ" -d --start-address=$A --stop-address=0x4c80 "$L" | tail -n +7
echo "=== plt dlopen/dlsym ==="
"$NJ" -d "$L" | grep -E '<dlopen@plt>|<dlsym@plt>|dlopen@plt|dlsym@plt' | head -20
echo "=== sections ==="
"$RD" -S "$L" | sed -n '1,40p'
