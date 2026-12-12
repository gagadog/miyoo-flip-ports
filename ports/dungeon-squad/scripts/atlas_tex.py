#!/usr/bin/env python3
import UnityPy

p = ("/mnt/d/wendang/默认项目/ds-port/work/apk_raw/assets/aa/Android/"
     "defaultlocalgroup_assets_all_ff7175fcd5900886c39222138206abe6.bundle")
env = UnityPy.load(p)
for obj in env.objects:
    if obj.type.name != "SpriteAtlas":
        continue
    d = obj.read()
    print("ATLAS", d.m_Name)
    for k, v in d.__dict__.items():
        if "Texture" in k or "texture" in k:
            print("  ", k, type(v))
    # packed textures may be under m_PackedTextures / m_PackedSprites
    for attr in ("m_PackedTextures", "m_PackedSprites"):
        if hasattr(d, attr):
            lst = getattr(d, attr)
            print("  ", attr, len(lst))
