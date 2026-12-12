#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
NJ="$B/aarch64-buildroot-linux-gnu-objdump"
NM="$B/aarch64-buildroot-linux-gnu-nm"
RD="$B/aarch64-buildroot-linux-gnu-readelf"
L="/mnt/d/wendang/默认项目/dv2-port/cn/lib"
echo "=== libmain exports ==="
"$NM" -D --defined-only "$L/libmain.so"
echo "=== libmain JNI_OnLoad 0x4a70 ==="
"$NJ" -d --start-address=0x4a70 --stop-address=0x4b80 "$L/libmain.so" | tail -n +7
echo "=== libmain strings ==="
strings -a "$L/libmain.so" | head -40
echo "=== libBedo exports (JNI) ==="
"$NM" -D --defined-only "$L/../lib/libBedo.so" 2>/dev/null | grep -i -E 'JNI|kairo|OnLoad' | head -20
echo "=== libBedo strings (so/apk) ==="
strings -a "$L/../lib/libBedo.so" 2>/dev/null | grep -E '\.so|classes|kairo|unity|il2cpp|JNI' | head -40
