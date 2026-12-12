#!/usr/bin/env python3
"""Point the Addressables bundle at the extracted file instead of jar:file://.

Dungeon Squad keeps its SpriteAtlas bundle in assets/aa/Android. On the ua_host
player the jar:file<apk>!/assets path does not reach it, so the game's
SpriteAtlas requests come back empty and the UI renders black. Rewriting the
catalog's internal id to a real path lets AssetBundle.LoadFromFile open the
extracted bundle directly.
"""
import json
import os
import shutil
import sys
import zipfile

ROOT = "/mnt/d/wendang/默认项目/ds-port"
APP = os.path.join(ROOT, "build/app/App/DungeonSquad/arm64")
CAT = os.path.join(APP, "assets/aa/catalog.json")
APK = os.path.join(APP, "game.apk")
DEVICE_AA = "/mnt/sdcard/App/DungeonSquad/arm64/assets/aa"

d = json.load(open(CAT, encoding="utf-8"))
ids = d["m_InternalIds"]
old = ids[0]
bundle = old.rsplit("/", 1)[-1]
new = "file://" + DEVICE_AA + "/Android/" + bundle
ids[0] = new
with open(CAT, "w", encoding="utf-8") as f:
    json.dump(d, f, ensure_ascii=False, separators=(",", ":"))
print("catalog:", old, "->", new)

# rewrite the APK with the patched catalog in place (assets stay stored)
patched = APK + ".new"
with zipfile.ZipFile(APK, "r") as zin, zipfile.ZipFile(patched, "w", allowZip64=True) as zout:
    for info in zin.infolist():
        data = zin.read(info.filename)
        if info.filename == "assets/aa/catalog.json":
            data = open(CAT, "rb").read()
        zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
        zi.external_attr = info.external_attr
        zi.compress_type = info.compress_type
        zout.writestr(zi, data)
os.replace(patched, APK)
print("apk repacked:", os.path.getsize(APK))
