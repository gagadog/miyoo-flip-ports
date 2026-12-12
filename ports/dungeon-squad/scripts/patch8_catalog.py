#!/usr/bin/env python3
import json
import os
import zipfile

APP = "/mnt/d/wendang/默认项目/ds-port/build8/app/App/DungeonSquad8/arm64"
CAT = os.path.join(APP, "assets/aa/catalog.json")
APK = os.path.join(APP, "game.apk")

d = json.load(open(CAT, encoding="utf-8"))
old = d["m_InternalIds"][0]
bundle = old.rsplit("/", 1)[-1]
new = "file:///mnt/sdcard/App/DungeonSquad8/arm64/assets/aa/Android/" + bundle
d["m_InternalIds"][0] = new
json.dump(d, open(CAT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(old, "->", new)

patched = APK + ".new"
with zipfile.ZipFile(APK) as zin, zipfile.ZipFile(patched, "w", allowZip64=True) as zout:
    for info in zin.infolist():
        data = zin.read(info.filename)
        if info.filename == "assets/aa/catalog.json":
            data = open(CAT, "rb").read()
        zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
        zi.external_attr = info.external_attr
        zi.compress_type = info.compress_type
        zout.writestr(zi, data)
os.replace(patched, APK)
print("apk", os.path.getsize(APK))
