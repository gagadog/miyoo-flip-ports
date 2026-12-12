#!/bin/sh
set -e
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
AS="$B/aarch64-buildroot-linux-gnu-as"
OC="$B/aarch64-buildroot-linux-gnu-objcopy"
SRC="/mnt/d/wendang/默认项目/dv2-port/shim/idx_log.S"
"$AS" -o /tmp/idx_log.o "$SRC"
"$OC" -O binary /tmp/idx_log.o /tmp/idx_log.bin
ls -l /tmp/idx_log.bin
"$B/aarch64-buildroot-linux-gnu-objdump" -d /tmp/idx_log.o | tail -n +7
