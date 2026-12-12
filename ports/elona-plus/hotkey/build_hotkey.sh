#!/bin/bash
set -e
export PATH=/home/wang/miyoo-local/aarch64-rk3566/bin:$PATH
CC=/home/wang/miyoo-local/aarch64-rk3566/bin/aarch64-buildroot-linux-gnu-gcc
SYS=/home/wang/miyoo-local/miyoo355_sdk_release/staging
SRC=/mnt/c/Users/wang/AppData/Local/Temp/opencode/elona_linux/hotkey/elona_hotkey.c
OUT=/mnt/c/Users/wang/AppData/Local/Temp/opencode/elona_linux/app/bin/elona_hotkey
"$CC" --sysroot="$SYS" -O2 -static -o "$OUT" "$SRC"
ls -l "$OUT"
