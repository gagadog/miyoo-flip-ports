#!/bin/bash
SDK="/mnt/d/wendang/默认项目/miyoo-sdk"
for f in \
  "$SDK/dist/runtime/gpu/libmali.so.1" \
  "$SDK/Miyoo Flip SDK/libmali/lib/aarch64-linux-gnu/libmali-bifrost-g52-g13p0-gbm.so" \
  "$SDK/Miyoo Flip SDK/libmali/lib/aarch64-linux-gnu/libmali-bifrost-g52-g13p0-wayland-gbm.so" \
  "$SDK/Miyoo Flip SDK/libmali/lib/aarch64-linux-gnu/libmali-bifrost-g52-g13p0-dummy-gbm.so" \
  "$SDK/Miyoo Flip SDK/libmali/lib/aarch64-linux-gnu/libmali-bifrost-g52-g13p0-x11-gbm.so"
do
  echo "== $f"
  if [ -f "$f" ]; then
    ls -lh "$f" | awk '{print $5}'
    readelf --dyn-syms -W "$f" 2>/dev/null | grep -c ' vk' | sed 's/^/vk-symbols: /'
    readelf --dyn-syms -W "$f" 2>/dev/null | grep ' vk' | head -5
  else
    echo missing
  fi
done
