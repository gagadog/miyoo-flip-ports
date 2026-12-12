#!/usr/bin/env python3
"""Fix the 1.08.8 test build: IAP ret patch, file:// catalog with m_Crc=0."""
import base64
import json
import os
import shutil
import struct
import zipfile

ROOT = "/mnt/d/wendang/默认项目/ds-port"
APP = os.path.join(ROOT, "build8/app/App/DungeonSquad8")
ARM = os.path.join(APP, "arm64")

# 1. libil2cpp: PurchaseMgr.InitializePurchasing -> ret
src = os.path.join(ROOT, "work/apk8/lib/arm64-v8a/libil2cpp.so")
dst = os.path.join(ARM, "lib/libil2cpp.so")
shutil.copyfile(src, dst)
with open(dst, "r+b") as f:
    f.seek(0x20C2690)
    f.write(b"\xc0\x03\x5f\xd6")
print("lib patched")

# 2. catalog: file:// + m_Crc=0 (keep original size)
cat = os.path.join(ARM, "assets/aa/catalog.json")
pristine = os.path.join(ROOT, "work/apk8/assets/aa/catalog.json")
shutil.copyfile(pristine, cat)
d = json.load(open(cat, encoding="utf-8"))
old = d["m_InternalIds"][0]
bundle = old.rsplit("/", 1)[-1]
d["m_InternalIds"][0] = "file:///mnt/sdcard/App/DungeonSquad8/arm64/assets/aa/Android/" + bundle
raw = base64.b64decode(d["m_ExtraDataString"])
i = raw.find(b'{\x00"')
jlen = struct.unpack("<I", raw[i - 4:i])[0]
opts = json.loads(raw[i:i + jlen].decode("utf-16-le"))
opts["m_Crc"] = 0
newjs = json.dumps(opts, separators=(",", ":")).encode("utf-16-le")
d["m_ExtraDataString"] = base64.b64encode(raw[:i - 4] + struct.pack("<I", len(newjs)) + newjs).decode("ascii")
json.dump(d, open(cat, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

# 3. repack APK with the catalog
apk = os.path.join(ARM, "game.apk")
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

# 4. SDL launch
launch = """#!/bin/sh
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
"""
open(os.path.join(APP, "launch.sh"), "w", newline="\n").write(launch)
print("launch written")
