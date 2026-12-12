#!/usr/bin/env python3
"""Paint every texture 64x64 magenta -> a tiny bundle for a visibility test."""
import glob
import os
import UnityPy
from PIL import Image

SRC = ("/mnt/d/wendang/默认项目/ds-port/work/apk_raw/assets/aa/Android/"
       "defaultlocalgroup_assets_all_ff7175fcd5900886c39222138206abe6.bundle")
OUT = "/mnt/d/wendang/默认项目/ds-port/build/magenta_small"

env = UnityPy.load(SRC)
n = 0
for obj in env.objects:
    if obj.type.name != "Texture2D":
        continue
    d = obj.read()
    try:
        d.image = Image.new("RGBA", (64, 64), (255, 0, 255, 255))
        d.save()
        n += 1
    except Exception as e:
        print("skip", getattr(d, "m_Name", "?"), e)
print("painted", n)
env.save(out_path=OUT)
for p in glob.glob(OUT + "/*.bundle"):
    print("out", p, os.path.getsize(p))
