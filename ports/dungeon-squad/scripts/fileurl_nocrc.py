#!/usr/bin/env python3
"""Original catalog: file:// bundle URL and CRC check off (m_Crc=0).

The host's UnityWebRequest computes a wrong CRC for local files (the same
'calculated' value for different bundles), so Addressables refuses the bundle.
The bundle itself is untouched, so skipping the CRC is safe here.
"""
import base64
import json
import os
import shutil
import struct
import zipfile

ROOT = "/mnt/d/wendang/默认项目/ds-port"
SRC = os.path.join(ROOT, "work/apk_raw/assets/aa/catalog.json")
APP = os.path.join(ROOT, "build/app/App/DungeonSquad/arm64")
CAT = os.path.join(APP, "assets/aa/catalog.json")
APK = os.path.join(APP, "game.apk")

shutil.copyfile(SRC, CAT)
d = json.load(open(CAT, encoding="utf-8"))
old = d["m_InternalIds"][0]
bundle = old.rsplit("/", 1)[-1]
d["m_InternalIds"][0] = "file:///mnt/sdcard/App/DungeonSquad/arm64/assets/aa/Android/" + bundle

raw = base64.b64decode(d["m_ExtraDataString"])
i = raw.find(b'{\x00"')
jlen = struct.unpack("<I", raw[i - 4:i])[0]
opts = json.loads(raw[i:i + jlen].decode("utf-16-le"))
print("size/crc before", opts["m_BundleSize"], opts["m_Crc"])
opts["m_Crc"] = 0
newjs = json.dumps(opts, separators=(",", ":")).encode("utf-16-le")
d["m_ExtraDataString"] = base64.b64encode(raw[:i - 4] + struct.pack("<I", len(newjs)) + newjs).decode("ascii")
json.dump(d, open(CAT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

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
print("ok", os.path.getsize(APK))
