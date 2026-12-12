#!/bin/bash
set -eu
ROOT="/mnt/d/wendang/默认项目/ds-port"
APP="$ROOT/build/app/App/DungeonSquad"
APK="$ROOT/apk/DungeonSquad-v1.08.12.apk"

mkdir -p "$ROOT/build/icon"
unzip -o -j "$APK" "res/mipmap-xxxhdpi-v4/app_icon.png" -d "$ROOT/build/icon" >/dev/null
python3 "/mnt/d/wendang/默认项目/dm-port/scripts/make_icon.py" \
  "$ROOT/build/icon/app_icon.png" "$APP/icon.png"
ls -l "$APP/icon.png"
