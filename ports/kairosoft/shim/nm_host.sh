#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
H="/mnt/d/wendang/默认项目/dv2-port/device-stock/App/DungeonVillage2/arm64/ua_host64"
"$B/aarch64-buildroot-linux-gnu-nm" -D "$H" | grep -E 'so_dl|so_find|dlopen|dlsym|il2cpp' | head -30
