#!/bin/bash
set -eu
ROOT="/mnt/d/wendang/默认项目/ds-port"
SRC="$ROOT/work/apk8"
OUT="$ROOT/build8/app/App/DungeonSquad8/arm64"
HOST="/mnt/d/wendang/默认项目/dv2-port/shim/ua_host_sdk"

echo "== package strings"
strings -el "$SRC/AndroidManifest.xml" | grep -m5 -E 'com\.GameCoaster|dungeon' || true

rm -rf "$OUT"
mkdir -p "$OUT/lib" "$OUT/assets" "$OUT/data" "$OUT/files" "$OUT/cache" "$OUT/external"
cp -a "$SRC/assets/." "$OUT/assets/"
for f in "$SRC"/lib/arm64-v8a/*.so; do
  b=$(basename "$f")
  case "$b" in
    libpairipcore.so|libstub.so|liba.so) echo "skip $b" ;;
    *) cp -a "$f" "$OUT/lib/$b" ;;
  esac
done
cp -a "$HOST" "$OUT/ua_host64"
chmod +x "$OUT/ua_host64"
ls "$OUT/lib"
du -sh "$OUT"
