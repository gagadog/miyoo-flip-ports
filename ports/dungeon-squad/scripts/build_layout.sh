#!/bin/bash
set -eu
ROOT="/mnt/d/wendang/默认项目/ds-port"
SRC="$ROOT/work/apk_raw"
OUT="$ROOT/build/app/App/DungeonSquad/arm64"
HOST="/mnt/d/wendang/默认项目/dv2-port/shim/ua_host_sdk"

rm -rf "$OUT"
mkdir -p "$OUT/lib" "$OUT/assets" "$OUT/data" "$OUT/files" "$OUT/cache" "$OUT/external"

cp -a "$SRC/assets/." "$OUT/assets/"
for f in "$SRC"/lib/arm64-v8a/*.so; do
  b=$(basename "$f")
  case "$b" in
    libAPKVISION.so|libpairipcore.so|libstub.so) echo "skip $b" ;;
    *) cp -a "$f" "$OUT/lib/$b" ;;
  esac
done
cp -a "$HOST" "$OUT/ua_host64"
chmod +x "$OUT/ua_host64"

cat > "$OUT/android_package.json" <<'EOF'
{
  "package": "com.GameCoaster.DungeonSquad",
  "apk": "game.apk",
  "version_code": 10812,
  "version_name": "1.08.12",
  "min_sdk": 23,
  "target_sdk": 33,
  "source": "apk",
  "unity_version": "2021.3.45f1",
  "meta_data": {
    "unity.splash-mode": "0",
    "unity.leave-application": "false"
  }
}
EOF

du -sh "$OUT"
ls "$OUT/lib"
