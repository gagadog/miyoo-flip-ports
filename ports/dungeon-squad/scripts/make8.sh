#!/bin/bash
set -eu
ROOT="/mnt/d/wendang/默认项目/ds-port"
APP="$ROOT/build8/app/App/DungeonSquad8"
ARM="$APP/arm64"

python3 "$ROOT/scripts/repack_store.py" "$ROOT/apk/DungeonSquad-v1.08.8.apk" "$ARM/game.apk"

python3 - <<'EOF'
import json, os, zipfile
app = "/mnt/d/wendang/默认项目/ds-port/build8/app/App/DungeonSquad8/arm64"
cat = os.path.join(app, "assets/aa/catalog.json")
d = json.load(open(cat, encoding="utf-8"))
old = d["m_InternalIds"][0]
bundle = old.rsplit("/", 1)[-1]
new = "/mnt/sdcard/App/DungeonSquad8/arm64/assets/aa/Android/" + bundle
d["m_InternalIds"][0] = new
json.dump(d, open(cat, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("catalog", old, "->", new)

apk = os.path.join(app, "game.apk")
patched = apk + ".new"
with zipfile.ZipFile(apk) as zin, zipfile.ZipFile(patched, "w", allowZip64=True) as zout:
    for info in zin.infolist():
        data = zin.read(info.filename)
        if info.filename == "assets/aa/catalog.json":
            data = open(cat, "rb").read()
        zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
        zi.external_attr = info.external_attr
        zi.compress_type = info.compress_type
        zout.writestr(zi, data)
os.replace(patched, apk)
print("apk", os.path.getsize(apk))
EOF

cat > "$ARM/android_package.json" <<'EOF'
{
  "package": "com.GameCoaster.DungeonSquad",
  "apk": "game.apk",
  "version_code": 10808,
  "version_name": "1.08.8",
  "min_sdk": 23,
  "target_sdk": 33,
  "source": "apk",
  "unity_version": "2021.3.40f1",
  "meta_data": {
    "unity.splash-mode": "0",
    "unity.leave-application": "false"
  }
}
EOF

cat > "$APP/config.json" <<'EOF'
{
  "package": "com.GameCoaster.DungeonSquad.port",
  "label": "Dungeon Squad",
  "label.ch.lang": "地牢小队",
  "icon": "icon.png",
  "iconsel": "icon.png",
  "launch": "launch.sh",
  "description": "Dungeon Squad 1.08.8 (Unity 2021.3 IL2CPP) personal port"
}
EOF

cat > "$APP/launch.sh" <<'EOF'
#!/bin/sh
APP=/mnt/SDCARD/App/DungeonSquad8
BASE=$APP/arm64
cd "$APP" || exit 1
export HOME="$APP/home"
export SDL_VIDEODRIVER=kmsdrm
export SDL_AUDIODRIVER=alsa
export LD_LIBRARY_PATH="$BASE/lib:/mnt/SDCARD/pyui/lib:/usr/lib:/usr/lib32${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export SDL_GAMECONTROLLERCONFIG_FILE="${SDL_GAMECONTROLLERCONFIG_FILE:-/mnt/SDCARD/App/PortMaster/gamecontrollerdb.txt}"
export UA_SCRIPTING=il2cpp
export UA_PAD_NAME="Xbox Wireless Controller"
HOST="$BASE/ua_host64"
export UA_DISPLAY=fbdev
export UA_ASPECT=16:9
export UA_POINTER=touch
export UA_POINTER_MOVE=lstick
export UA_POINTER_SPEED=2
export UA_POINTER_BUTTONS="a:left"
export UA_KEYMAP="b:back,guide:back"
mkdir -p "$HOME"
chmod +x "$HOST"
: > "$APP/run.log"
echo "=== DungeonSquad8 $(date) ===" >> "$APP/run.log"
"$HOST" "$BASE" >> "$APP/run.log" 2>&1
EOF
chmod +x "$APP/launch.sh"
cp "/mnt/d/wendang/默认项目/dm-port/build/app/App/DungeonMaker/exitwatch.py" "$APP/exitwatch.py"
cp "/mnt/d/wendang/默认项目/dm-port/build/app/App/DungeonMaker/icon.png" "$APP/icon.png" || true
echo OK
