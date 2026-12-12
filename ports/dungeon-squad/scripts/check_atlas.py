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
    for attr in ("m_PackedSprites", "m_PackedTextures", "m_RenderDataMap", "m_IsVariant"):
        if hasattr(d, attr):
            v = getattr(d, attr)
            try:
                n = len(v)
            except Exception:
                n = v
            print("  ", attr, n)
    try:
        print("   sprites sample", [(s.collect().read().m_Name if hasattr(s, "collect") else s) for s in d.m_PackedSprites[:3]])
    except Exception as e:
        print("   sprite names error", e)
