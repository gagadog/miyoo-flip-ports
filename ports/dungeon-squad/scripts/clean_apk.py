#!/usr/bin/env python3
"""Restore a clean 1.08.12 APK (no red-camera experiment) + file:// catalog."""
import os
import subprocess
import zipfile

ROOT = "/mnt/d/wendang/默认项目/ds-port"
APK = os.path.join(ROOT, "build/app/App/DungeonSquad/arm64/game.apk")
CAT = os.path.join(ROOT, "build/app/App/DungeonSquad/arm64/assets/aa/catalog.json")
SRC = os.path.join(ROOT, "apk/DungeonSquad-v1.08.12.apk")

subprocess.check_call(["python3", os.path.join(ROOT, "scripts/repack_store.py"), SRC, APK])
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
print("clean apk", os.path.getsize(APK))
