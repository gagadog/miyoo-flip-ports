#!/bin/bash
set -eu
ROOT="/mnt/d/wendang/默认项目"
SRC="$ROOT/dm-port/work/apk_raw"
OUT="$ROOT/dm-port/build/app/App/DungeonMaker/arm64"
HOST="$ROOT/dv2-port/shim/ua_host_sdk"

rm -rf "$OUT"
mkdir -p "$OUT/lib" "$OUT/assets" "$OUT/data" "$OUT/files" "$OUT/cache" "$OUT/external"

cp -a "$SRC/assets/." "$OUT/assets/"
for f in libmain.so libunity.so libil2cpp.so; do cp -a "$SRC/lib/arm64-v8a/$f" "$OUT/lib/$f"; done
cp -a "$HOST" "$OUT/ua_host64"
chmod +x "$OUT/ua_host64"

cat > "$OUT/android_package.json" <<'EOF'
{
  "package": "com.GameCoaster.DungeonMaker",
  "apk": "game.apk",
  "version_code": 11132,
  "version_name": "1.11.32",
  "min_sdk": 23,
  "target_sdk": 33,
  "source": "apk",
  "unity_version": "2021.3.45f2",
  "meta_data": {
    "unity.splash-mode": "0",
    "unity.leave-application": "false"
  }
}
EOF

du -sh "$OUT"
ls -la "$OUT"
