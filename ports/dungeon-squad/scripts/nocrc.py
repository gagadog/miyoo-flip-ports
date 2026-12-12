#!/usr/bin/env python3
"""Set m_Crc=0 in the catalog's AssetBundleRequestOptions (skip CRC check)."""
import base64
import json
import os
import struct
import zipfile

APP = "/mnt/d/wendang/默认项目/ds-port/build/app/App/DungeonSquad/arm64"
CAT = os.path.join(APP, "assets/aa/catalog.json")
APK = os.path.join(APP, "game.apk")

d = json.load(open(CAT, encoding="utf-8"))
raw = base64.b64decode(d["m_ExtraDataString"])
i = raw.find(b'{\x00"')
jlen = struct.unpack("<I", raw[i - 4:i])[0]
opts = json.loads(raw[i:i + jlen].decode("utf-16-le"))
print("old crc/size", opts.get("m_Crc"), opts.get("m_BundleSize"))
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
