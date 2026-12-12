#!/bin/bash
SDK="/mnt/d/wendang/默认项目/miyoo-sdk"
DEV="/mnt/c/Users/wang/AppData/Local/Temp/opencode/libmali-device.so"
for f in \
  "$SDK/Miyoo Flip SDK/aarch64-rk3566/aarch64-buildroot-linux-gnu/sysroot/usr/lib/libmali.so.1.9.0" \
  "$SDK/dist/runtime/gpu/libmali.so.1" \
  "$SDK/kodi/out/libmali-working.so" \
  "$DEV"
do
  echo "== $f"
  if [ -f "$f" ]; then
    ls -lh "$f" | awk '{print $5, $9}'
    readelf --dyn-syms -W "$f" 2>/dev/null | grep -iE 'vk_icd|vkGetInstanceProcAddr|vkEnumerateInstance' | head -8
  else
    echo "missing"
  fi
done
echo "--- variants ---"
find "$SDK" \( -iname '*mali*.so*' -o -iname '*vulkan*.so*' \) 2>/dev/null | head -50
