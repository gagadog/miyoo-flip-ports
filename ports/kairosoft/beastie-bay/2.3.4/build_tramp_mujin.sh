#!/bin/sh
set -e
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
cd /mnt/d/wendang/默认项目/dv2-port/mujin
"$B/aarch64-buildroot-linux-gnu-as" -o tramp_mujin.o tramp_mujin.S
"$B/aarch64-buildroot-linux-gnu-ld" -Ttext=0x4000 -e _tramp \
    --defsym dlopen_plt=0x8e0 --defsym dlsym_plt=0x8c0 --defsym orig_next=0x970 \
    -o tramp_mujin.elf tramp_mujin.o
"$B/aarch64-buildroot-linux-gnu-objcopy" -O binary tramp_mujin.elf tramp_mujin.bin
ls -l tramp_mujin.bin
"$B/aarch64-buildroot-linux-gnu-objdump" -d tramp_mujin.elf | sed -n '/<_tramp>:/,/str_sym/p'
