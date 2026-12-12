#!/bin/sh
set -e
W="/mnt/d/wendang/默认项目/dv2-port/mujin"
A="$W/app/App/Mujin/arm64"
mkdir -p "$A/lib"
cp "$W/lib/libil2cpp.so" "$A/lib/libil2cpp.so"
cp "$W/lib/libunity.so" "$A/lib/libunity.so"
cp "/mnt/d/wendang/默认项目/dv2-port/device-stock/App/DungeonVillage2/arm64/ua_host64" "$A/ua_host64"
cp "/mnt/d/wendang/默认项目/dv2-port/device-stock/App/DungeonVillage2/arm64/lib/libkairo.so" "$A/lib/libkairo.so"
cp "/mnt/d/wendang/默认项目/dv2-port/device-stock/App/DungeonVillage2/arm64/lib/libsigshim.so" "$A/lib/libsigshim.so"
python "$W/patch_libmain_mujin.py" "$W/lib/libmain.so" "$W/tramp_mujin.bin" "$A/lib/libmain.so"
ls -l "$A" "$A/lib"
