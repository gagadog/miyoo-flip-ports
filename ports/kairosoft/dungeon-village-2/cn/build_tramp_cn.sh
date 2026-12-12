#!/bin/sh
set -e
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
cd /mnt/d/wendang/默认项目/dv2-port/cn
"$B/aarch64-buildroot-linux-gnu-as" -o tramp_cn.o tramp_cn.S
"$B/aarch64-buildroot-linux-gnu-ld" -Ttext=0x6000 -e _tramp \
    --defsym dlopen_plt=0x4ed0 --defsym dlsym_plt=0x4ea0 --defsym orig_next=0x4a74 \
    -o tramp_cn.elf tramp_cn.o
"$B/aarch64-buildroot-linux-gnu-objcopy" -O binary tramp_cn.elf tramp_cn.bin
ls -l tramp_cn.bin
