#!/bin/sh
set -e
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
cd /mnt/d/wendang/默认项目/dv2-port/gds
"$B/aarch64-buildroot-linux-gnu-as" -o tramp.o tramp.S
"$B/aarch64-buildroot-linux-gnu-ld" -Ttext=0x6000 -e _tramp \
    --defsym dlopen_plt=0x4ed0 --defsym dlsym_plt=0x4ea0 --defsym orig_next=0x4a74 \
    -o tramp.elf tramp.o
"$B/aarch64-buildroot-linux-gnu-objcopy" -O binary tramp.elf tramp.bin
ls -l tramp.bin
