#!/bin/sh
set -e
B="/tmp/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
CC="$B/aarch64-buildroot-linux-gnu-gcc"
JNI="/tmp/pmu-src/runtime/jni/include"
OUT="/tmp/dv2-port/shim"
mkdir -p /tmp/bionicstub
cd /tmp/bionicstub
"$CC" -shared -nostdlib -Wl,-soname,libc.so -o libc.so -x c /dev/null
"$CC" -shared -nostdlib -Wl,-soname,libdl.so -o libdl.so -x c /dev/null
"$CC" -shared -nostdlib -Wl,-soname,libm.so -o libm.so -x c /dev/null
"$CC" -shared -fPIC -O2 -nostdlib -I"$JNI" -Wl,-soname,libkairo.so \
    -L/tmp/bionicstub -Wl,--no-as-needed -l:libc.so -l:libdl.so -l:libm.so \
    -o "$OUT/libkairo.so" "$OUT/libkairo.c"
echo '--- dynamic ---'
"$B/aarch64-buildroot-linux-gnu-readelf" -d "$OUT/libkairo.so" | grep -E 'NEEDED|SONAME'
echo '--- exported ---'
"$B/aarch64-buildroot-linux-gnu-nm" -D "$OUT/libkairo.so" | head -20
