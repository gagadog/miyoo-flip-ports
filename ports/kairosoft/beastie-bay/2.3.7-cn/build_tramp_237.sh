#!/bin/sh
set -e
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
cd /mnt/d/wendang/默认项目/dv2-port/mujin237
"$B/aarch64-buildroot-linux-gnu-as" -o tramp_237.o tramp_237.S
"$B/aarch64-buildroot-linux-gnu-ld" -Ttext=0x6000 -e _tramp \
    --defsym dlopen_plt=0x4ed0 --defsym dlsym_plt=0x4ea0 --defsym orig_next=0x4a74 \
    -o tramp_237.elf tramp_237.o
"$B/aarch64-buildroot-linux-gnu-objcopy" -O binary tramp_237.elf tramp_237.bin
ls -l tramp_237.bin
"$B/aarch64-buildroot-linux-gnu-objdump" -d tramp_237.elf | sed -n '/<_tramp>:/,/str_sym/p'
