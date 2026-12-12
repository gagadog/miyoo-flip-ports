#!/bin/bash
set -eu
ROOT="/mnt/d/wendang/默认项目/dm-port"
APK="$ROOT/apk/DungeonMaker-v1.11.32.apk"
OUT="$ROOT/build/icon-src.png"
mkdir -p "$ROOT/build/icon"
unzip -o -j "$APK" "res/mipmap-xxxhdpi/app_icon.png" -d "$ROOT/build/icon" >/dev/null
python3 "$ROOT/scripts/make_icon.py" "$ROOT/build/icon/app_icon.png" "$ROOT/build/app/App/DungeonMaker/icon.png"
python3 "$ROOT/scripts/make_icon.py" "$ROOT/build/icon/app_icon.png" "$ROOT/build/app/App/DungeonMaker/cover.png"
rm -rf "$ROOT/build/app/App/DungeonMaker/arm64/assets/bin"
rm -f "$ROOT/build/App-DungeonMaker"*.ppm
du -sh "$ROOT/build/app/App/DungeonMaker" "$ROOT/build/app/App/DungeonMaker/arm64"/* | sort -h
