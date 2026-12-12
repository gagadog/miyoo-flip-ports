#!/usr/bin/env python3
"""Paint every texture in the Addressables bundle bright magenta and save it.

Diagnostic: if the game's UI turns magenta, the atlas textures are what the
screen shows; if it stays black, the UI is covered by something else.
"""
import os
import UnityPy
from PIL import Image

SRC = ("/mnt/d/wendang/默认项目/ds-port/work/apk_raw/assets/aa/Android/"
       "defaultlocalgroup_assets_all_ff7175fcd5900886c39222138206abe6.bundle")
DST = "/mnt/d/wendang/默认项目/ds-port/build/magenta.bundle"

env = UnityPy.load(SRC)
n = 0
for obj in env.objects:
    if obj.type.name != "Texture2D":
        continue
    d = obj.read()
    try:
        w, h = d.m_Width, d.m_Height
        d.image = Image.new("RGBA", (w, h), (255, 0, 255, 255))
        d.save()
        n += 1
    except Exception as e:
        print("skip", getattr(d, "m_Name", "?"), e)
print("painted", n)

saved = env.save(out_path="/mnt/d/wendang/默认项目/ds-port/build/magenta_out")
print("saved files", list(saved.keys()) if isinstance(saved, dict) else saved)
import glob
for p in glob.glob("/mnt/d/wendang/默认项目/ds-port/build/magenta_out/*.bundle"):
    print("out", p, os.path.getsize(p))

