#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
LIB="/mnt/d/wendang/默认项目/dv2-port/cn/lib"
echo "=== libmain symbols ==="
"$B/aarch64-buildroot-linux-gnu-nm" -D "$LIB/libmain.so" | head -30
echo "=== libmain JNI_OnLoad ==="
"$B/aarch64-buildroot-linux-gnu-objdump" -d "$LIB/libmain.so" | grep -A 25 '<JNI_OnLoad>' | head -40
echo "=== libil2cpp DisplayMetrics/SupportsDepth24 in dump ==="
grep -n "class DisplayMetrics\|SupportsDepth24\|GetPreferenceKeys\|class KairoPlugin" "$TMPDIR/dump.cs" 2>/dev/null | head
