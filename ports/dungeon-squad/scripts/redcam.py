#!/usr/bin/env python3
"""Diagnostic: paint every Camera background bright red in data.unity3d.

If the menu becomes red, URP's final blit works and the problem is the UI
content. If it stays black, the final blit is not showing the camera.
"""
import glob
import os
import UnityPy
import zipfile

ROOT = "/mnt/d/wendang/默认项目/ds-port"
SRC = os.path.join(ROOT, "work/apk_raw/assets/bin/Data/data.unity3d")
OUTDIR = os.path.join(ROOT, "build/redcam")
APK = os.path.join(ROOT, "build/app/App/DungeonSquad/arm64/game.apk")

env = UnityPy.load(SRC)
n = 0
for obj in env.objects:
    if obj.type.name != "Camera":
        continue
    d = obj.read()
    c = d.m_BackGroundColor
    try:
        c.r, c.g, c.b, c.a = 1.0, 0.0, 0.0, 1.0
    except AttributeError:
        d.m_BackGroundColor = type(c)(1.0, 0.0, 0.0, 1.0)
    d.save()
    n += 1
print("cameras painted", n)
env.save(out_path=OUTDIR)
files = glob.glob(OUTDIR + "/*")
print("saved", files)
bundle = files[0]
print("bundle size", os.path.getsize(bundle))

patched = APK + ".new"
with zipfile.ZipFile(APK) as zin, zipfile.ZipFile(patched, "w", allowZip64=True) as zout:
    for info in zin.infolist():
        data = zin.read(info.filename)
        if info.filename == "assets/bin/Data/data.unity3d":
            data = open(bundle, "rb").read()
        zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
        zi.external_attr = info.external_attr
        zi.compress_type = zipfile.ZIP_STORED if info.filename.startswith("assets/") else info.compress_type
        zout.writestr(zi, data)
os.replace(patched, APK)
print("apk", os.path.getsize(APK))
