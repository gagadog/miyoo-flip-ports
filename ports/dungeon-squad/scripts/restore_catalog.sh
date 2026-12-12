#!/bin/bash
set -eu
ROOT="/mnt/d/wendang/默认项目/ds-port"
SRC="$ROOT/work/apk_raw"
APP="$ROOT/build/app/App/DungeonSquad/arm64"

# pristine catalog back in the extracted assets
cp "$SRC/assets/aa/catalog.json" "$APP/assets/aa/catalog.json"
grep -o 'RuntimePath[^"]*' "$APP/assets/aa/catalog.json" | head -1

# rebuild the store APK from the untouched original APK
python3 "$ROOT/scripts/repack_store.py" "$ROOT/apk/DungeonSquad-v1.08.12.apk" "$APP/game.apk"
