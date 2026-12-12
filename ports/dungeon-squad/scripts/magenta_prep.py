#!/usr/bin/env python3
"""Prepare the magenta-texture bundle test with a valid file:// catalog."""
import base64
import json
import os
import struct
import zipfile
import zlib

ROOT = "/mnt/d/wendang/默认项目/ds-port"
APP = os.path.join(ROOT, "build/app/App/DungeonSquad/arm64")
CAT = os.path.join(APP, "assets/aa/catalog.json")
APK = os.path.join(APP, "game.apk")
MAGENTA = os.path.join(ROOT, "build/magenta_out",
                       "defaultlocalgroup_assets_all_ff7175fcd5900886c39222138206abe6.bundle")

size = os.path.getsize(MAGENTA)
crc = 0
with open(MAGENTA, "rb") as f:
    while True:
        b = f.read(1 << 20)
        if not b:
            break
        crc = zlib.crc32(b, crc)
crc &= 0xFFFFFFFF
print("magenta size", size, "crc", crc)

d = json.load(open(CAT, encoding="utf-8"))
raw = base64.b64decode(d["m_ExtraDataString"])
i = raw.find(b'{\x00"')
if i < 4:
    raise SystemExit("json start not found")
jlen = struct.unpack("<I", raw[i - 4:i])[0]
js = raw[i:i + jlen].decode("utf-16-le")
opts = json.loads(js)
print("old bundle size/crc", opts.get("m_BundleSize"), opts.get("m_Crc"))
opts["m_BundleSize"] = size
opts["m_Crc"] = crc
newjs = json.dumps(opts, separators=(",", ":")).encode("utf-16-le")
newraw = raw[:i - 4] + struct.pack("<I", len(newjs)) + newjs
d["m_ExtraDataString"] = base64.b64encode(newraw).decode("ascii")
print("extra data", len(raw), "->", len(newraw))
json.dump(d, open(CAT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("catalog updated")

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
