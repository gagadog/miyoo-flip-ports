#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
NJ="$B/aarch64-buildroot-linux-gnu-objdump"
L="/mnt/d/wendang/默认项目/dv2-port/mujin/app/App/Mujin/arm64/lib/libil2cpp.so"
echo "===== Config..cctor stores to 0x40/0x44/0xAA ====="
"$NJ" -d --start-address=0x115BC38 --stop-address=0x115C574 "$L" | tail -n +7 | grep -E 'strb|str |#64\]|#68\]|#170\]|#0xaa' | head -120
echo "===== Config.Init stores ====="
"$NJ" -d --start-address=0x115A0C8 --stop-address=0x115BC38 "$L" | tail -n +7 | grep -E '#64\]|#68\]|#170\]|#0xaa' | head -40
