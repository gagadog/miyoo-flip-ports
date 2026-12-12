#!/usr/bin/env python3
"""Re-save the Addressables bundle with every texture inlined (no .resS stream).

The original bundle keeps texture pixels in an internal streamed .resS; on the
ua_host player the streamed reads come back empty, so the atlas textures are
black. Reading each texture and saving it back writes the pixels into the
serialized file itself.
"""
import glob
import os
import UnityPy

SRC = ("/mnt/d/wendang/默认项目/ds-port/work/apk_raw/assets/aa/Android/"
       "defaultlocalgroup_assets_all_ff7175fcd5900886c39222138206abe6.bundle")
OUT = "/mnt/d/wendang/默认项目/ds-port/build/inline_out"

env = UnityPy.load(SRC)
n = 0
for obj in env.objects:
    if obj.type.name != "Texture2D":
        continue
    d = obj.read()
    try:
        img = d.image
        d.image = img
        d.save()
        n += 1
    except Exception as e:
        print("skip", getattr(d, "m_Name", "?"), e)
print("inlined", n)
env.save(out_path=OUT)
for p in glob.glob(OUT + "/*.bundle"):
    print("out", p, os.path.getsize(p))
