#!/usr/bin/env python3
"""Repack the APK with every assets/ entry stored (no deflate).

ua_host / Unity 2021's ApkAddCentralDirectory reads entries straight from the
zip; deflated assets are not usable there. Other entries stay deflated.
"""
import os
import sys
import zipfile

src = sys.argv[1]
dst = sys.argv[2]
tmp = dst + ".part"

with zipfile.ZipFile(src, "r") as zin, zipfile.ZipFile(tmp, "w", allowZip64=True) as zout:
    for info in zin.infolist():
        name = info.filename
        store = name.startswith("assets/") or name == "AndroidManifest.xml" or name == "resources.arsc"
        data = zin.read(name)
        zi = zipfile.ZipInfo(name, date_time=info.date_time)
        zi.external_attr = info.external_attr
        zi.compress_type = zipfile.ZIP_STORED if store else zipfile.ZIP_DEFLATED
        zout.writestr(zi, data)

os.replace(tmp, dst)
print("wrote", dst, os.path.getsize(dst))
