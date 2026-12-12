#!/usr/bin/env python3
"""Zip the install tree (top-level docs + App/ + Roms/) into device-stock/WorldBox.zip."""
import os
import zipfile

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
base = os.path.join(root, "device-stock")
out = os.path.join(base, "WorldBox.zip")

count = 0
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as z:
    # top-level instructions first, so they are the first thing a user sees
    for name in ("INSTALL.txt", "安装与操作说明.txt", "README.md"):
        p = os.path.join(base, name)
        if os.path.isfile(p):
            z.write(p, name)
            count += 1
    for top in ("App", "Roms"):
        for dirpath, _dirs, files in os.walk(os.path.join(base, top)):
            for f in files:
                p = os.path.join(dirpath, f)
                arc = os.path.relpath(p, base).replace(os.sep, "/")
                z.write(p, arc)
                count += 1
print(f"{out}: {count} files, {os.path.getsize(out) / 1024 / 1024:.1f} MB")
