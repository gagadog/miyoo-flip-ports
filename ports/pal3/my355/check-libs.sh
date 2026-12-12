#!/bin/bash
# Inspect the Miyoo Flip SDK staging libs: which GL/EGL/Vulkan symbols are real.
set -e
SDK="${MIYOO_SDK:-/mnt/d/wendang/默认项目/miyoo-sdk/sdk}"
LIB="$SDK/miyoo355_sdk_release/staging/usr/lib"
NM="$SDK/aarch64-rk3566/bin/aarch64-buildroot-linux-gnu-nm"
RE="$SDK/aarch64-rk3566/bin/aarch64-buildroot-linux-gnu-readelf"

echo "== SONAMEs =="
for f in libEGL.so.1 libGLESv2.so.2 libmali.so.1 libSDL2-2.0.so.0.22.0 libopenal.so.1.21.1; do
    [ -e "$LIB/$f" ] && printf '%-32s ' "$f" && "$RE" -d "$LIB/$f" | awk '/SONAME/{print $NF}'
done

echo
echo "== libEGL exports =="
"$NM" -D --defined-only "$LIB/libEGL.so.1" | head -20

echo
echo "== libGLESv2 exports =="
"$NM" -D --defined-only "$LIB/libGLESv2.so.2" | head -20

echo
echo "== libmali: EGL/GL/Vulkan probes =="
for sym in eglGetPlatformDisplay eglInitialize eglCreateContext glClear glDrawArrays vkGetInstanceProcAddr vkCreateInstance; do
    if "$NM" -D --defined-only "$LIB/libmali.so.1" | grep -q " $sym\$"; then
        echo "  $sym: yes"
    else
        echo "  $sym: no"
    fi
done

echo
echo "== libmali: vulkan-ish symbols (first 20) =="
"$NM" -D --defined-only "$LIB/libmali.so.1" | grep -i 'vk' | head -20 || true

echo
echo "== SDL2 video/joystick drivers =="
strings "$LIB/libSDL2-2.0.so.0.22.0" | grep -E '^(KMSDRM|Wayland|X11|offscreen|dummy|evdev|linux)$' | sort -u || true

echo
echo "== staging /usr/include SDL2 =="
ls "$SDK/miyoo355_sdk_release/staging/usr/include/SDL2" 2>/dev/null | head
