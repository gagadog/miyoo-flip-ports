#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
LIB="/mnt/d/wendang/默认项目/dv2-port/device-stock/App/DungeonVillage2/arm64/lib/libunity.so"
"$B/aarch64-buildroot-linux-gnu-nm" -D "$LIB" 2>/dev/null | grep -iE 'CallStaticString|CallStaticObject|AndroidJNI' | head -20
echo "=== all dynsyms count ==="
"$B/aarch64-buildroot-linux-gnu-nm" -D "$LIB" 2>/dev/null | wc -l
