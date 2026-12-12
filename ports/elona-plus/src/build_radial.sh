#!/bin/bash
set -e
export PATH=/home/wang/miyoo-local/aarch64-rk3566/bin:$PATH
CC=/home/wang/miyoo-local/aarch64-rk3566/bin/aarch64-buildroot-linux-gnu-gcc
SYS=/home/wang/miyoo-local/miyoo355_sdk_release/staging
OUT=/mnt/c/Users/wang/AppData/Local/Temp/opencode/elona_linux/mods/radial/native/radial.so
mkdir -p "$(dirname "$OUT")"
"$CC" --sysroot="$SYS" -I/home/wang/sdl3-install/include -O2 -fPIC -shared -o "$OUT" \
  /mnt/c/Users/wang/AppData/Local/Temp/opencode/elona_linux/mods/radial/src/radial.c -ldl -lm
ls -l "$OUT"
