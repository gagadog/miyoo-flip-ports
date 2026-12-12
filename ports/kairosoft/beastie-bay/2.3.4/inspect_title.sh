#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
NJ="$B/aarch64-buildroot-linux-gnu-objdump"
L="/mnt/d/wendang/默认项目/dv2-port/mujin/app/App/Mujin/arm64/lib/libil2cpp.so"
echo "=== TitleForm.Init stores to 0x138 (312) ==="
"$NJ" -d --start-address=0x8A0494 --stop-address=0x8A150C "$L" | tail -n +7 | grep -E 'strb|str |#312|#316|#0x138' | head -80
echo "=== TitleForm.Draw stores/loads adOff ==="
"$NJ" -d --start-address=0x8A2900 --stop-address=0x8A5594 "$L" | tail -n +7 | grep -E '#312|#0x138|AD_OFF|adOff' | head -20
