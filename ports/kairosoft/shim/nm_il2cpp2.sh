#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
LIB="/mnt/d/wendang/默认项目/dv2-port/device-stock/App/DungeonVillage2/arm64/lib/libil2cpp.so"
"$B/aarch64-buildroot-linux-gnu-nm" -D "$LIB" | grep -E 'il2cpp_method_get_class|il2cpp_method_get_declaring_type|il2cpp_object_get_class'
