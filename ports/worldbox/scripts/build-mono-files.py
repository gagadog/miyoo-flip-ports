#!/usr/bin/env python3
"""Build the `files/mono` tree the game's own 2022.3 ua_mono_setup shim expects.

Layout produced (extracted into <appdata>/files):
    mono/lib/mono/4.5/*.dll   <- assets/Mono/Managed.zip
    mono/lib/*.so             <- assets/Mono/mono/lib/*.so
    mono/mono/*               <- assets/Mono/mono/mono/*

Usage: python build-mono-files.py <game_dir> <out_dir>
"""
import os
import shutil
import sys
import tarfile
import zipfile

game = sys.argv[1]
out = sys.argv[2]
if os.path.isdir(out):
    shutil.rmtree(out)
os.makedirs(out)

managed = os.path.join(out, "mono", "lib", "mono", "4.5")
os.makedirs(managed, exist_ok=True)

with zipfile.ZipFile(os.path.join(game, "assets", "Mono", "Managed.zip")) as z:
    count = 0
    for info in z.infolist():
        name = info.filename
        if name.startswith("__MACOSX/") or info.is_dir():
            continue
        base = os.path.basename(name)
        if not (base.endswith(".dll") or base.endswith(".mdb")):
            continue
        with z.open(info) as src, open(os.path.join(managed, base), "wb") as dst:
            shutil.copyfileobj(src, dst)
        count += 1
print("managed dlls:", count)

mono_src = os.path.join(game, "assets", "Mono", "mono")
for sub in ("lib", "mono"):
    src = os.path.join(mono_src, sub)
    dst = os.path.join(out, "mono", sub)
    if os.path.isdir(src):
        shutil.copytree(src, dst, dirs_exist_ok=True)
        print("copied", src, "->", dst)

# also keep a flat copy next to it, in case a path is built without /mono/lib
flat = os.path.join(out, "mono")
for name in os.listdir(managed):
    if name.endswith(".dll"):
        shutil.copy2(os.path.join(managed, name), os.path.join(flat, name))
print("done")
