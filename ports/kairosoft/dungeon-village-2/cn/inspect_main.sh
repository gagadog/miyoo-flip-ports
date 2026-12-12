#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
LIB="/mnt/d/wendang/默认项目/dv2-port/cn/lib/libmain.so"
echo "=== file size ==="
ls -l "$LIB"
echo "=== program headers ==="
"$B/aarch64-buildroot-linux-gnu-readelf" -l "$LIB" | head -30
echo "=== JNI_OnLoad 0x4a70 ==="
"$B/aarch64-buildroot-linux-gnu-objdump" -d --start-address=0x4a70 --stop-address=0x4b00 "$LIB" | tail -n +7
echo "=== plts ==="
"$B/aarch64-buildroot-linux-gnu-objdump" -d "$LIB" | grep -E '<dlopen@plt>|<dlsym@plt>|dlopen@plt|dlsym@plt' | head -10
