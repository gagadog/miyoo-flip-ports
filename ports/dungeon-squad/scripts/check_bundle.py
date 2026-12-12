#!/usr/bin/env python3
import collections
import UnityPy

p = ("/mnt/d/wendang/默认项目/ds-port/work/apk_raw/assets/aa/Android/"
     "defaultlocalgroup_assets_all_ff7175fcd5900886c39222138206abe6.bundle")

env = UnityPy.load(p)
c = collections.Counter()
for obj in env.objects:
    c[obj.type.name] += 1
print(c)
for obj in env.objects:
    if obj.type.name in ("SpriteAtlas", "Texture2D", "AssetBundle", "MonoBehaviour"):
        try:
            d = obj.read()
            print(obj.type.name, getattr(d, "m_Name", "?"))
        except Exception as e:
            print(obj.type.name, "read error", e)
