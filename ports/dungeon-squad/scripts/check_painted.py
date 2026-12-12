#!/usr/bin/env python3
import UnityPy

p = ("/mnt/d/wendang/默认项目/ds-port/build/magenta_out/"
     "defaultlocalgroup_assets_all_ff7175fcd5900886c39222138206abe6.bundle")
env = UnityPy.load(p)
n = 0
for obj in env.objects:
    if obj.type.name != "Texture2D":
        continue
    d = obj.read()
    sd = getattr(d, "m_StreamData", None)
    path = getattr(sd, "path", "") if sd else ""
    try:
        px = d.image.getpixel((0, 0))
    except Exception as e:
        px = "err %s" % e
    print(d.m_Name, "stream", repr(path)[:40], "pixel", px)
    n += 1
    if n >= 4:
        break
