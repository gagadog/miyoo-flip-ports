#!/bin/bash
set -e
SDK="${MIYOO_SDK:-/mnt/d/wendang/默认项目/miyoo-sdk/sdk}"
LIB="$SDK/miyoo355_sdk_release/staging/usr/lib"
NM="$SDK/aarch64-rk3566/bin/aarch64-buildroot-linux-gnu-nm"
RE="$SDK/aarch64-rk3566/bin/aarch64-buildroot-linux-gnu-readelf"

echo "== libmali EGL API =="
"$NM" -D --defined-only "$LIB/libmali.so.1" | grep -E ' (egl|gl)[A-Za-z0-9_]+$' | grep -E 'egl(Get|Initialize|Create|MakeCurrent|Swap|Choose|Bind|Terminate|Query)' | head -40

echo
echo "== libSDL2 DT_NEEDED =="
"$RE" -d "$LIB/libSDL2-2.0.so.0.22.0" | grep NEEDED

echo
echo "== SDL_config.h joystick/video bits =="
grep -E 'SDL_JOYSTICK|SDL_VIDEO_DRIVER|SDL_VIDEO_KMSDRM|SDL_INPUT_LINUX|SDL_HAPTIC' "$SDK/miyoo355_sdk_release/staging/usr/include/SDL2/SDL_config.h" || true

echo
echo "== libSDL2 joystick/evdev strings =="
strings "$LIB/libSDL2-2.0.so.0.22.0" | grep -Ei 'evdev|/dev/input|joystick' | head -20 || true
