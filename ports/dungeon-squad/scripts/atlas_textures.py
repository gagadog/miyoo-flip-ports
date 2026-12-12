#!/usr/bin/env python3
import UnityPy

p = ("/mnt/d/wendang/默认项目/ds-port/work/apk_raw/assets/aa/Android/"
     "defaultlocalgroup_assets_all_ff7175fcd5900886c39222138206abe6.bundle")
env = UnityPy.load(p)

tex = {}
for obj in env.objects:
    if obj.type.name != "Texture2D":
        continue
    d = obj.read()
    sd = getattr(d, "m_StreamData", None)
    path = getattr(sd, "path", "") if sd else ""
    size = getattr(sd, "size", 0) if sd else 0
    off = getattr(sd, "offset", 0) if sd else 0
    tex[obj.path_id] = d.m_Name
    print("TEX", d.m_Name, d.m_Width, "x", d.m_Height,
          "fmt", d.m_TextureFormat, "stream", repr(path), off, size)

for obj in env.objects:
    if obj.type.name != "SpriteAtlas":
        continue
    d = obj.read()
    print("ATLAS", d.m_Name)
    rdm = getattr(d, "m_RenderDataMap", None)
    if rdm is None:
        print("  no render data map")
        continue
    seen = set()
    for k, v in list(rdm.items())[:8]:
        try:
            t = v.m_Texture
            tid = t.path_id if hasattr(t, "path_id") else None
            print("  sprite", getattr(k, "first", k), "-> tex", tid, tex.get(tid, "?"))
            seen.add(tid)
        except Exception as e:
            print("  rdm error", e)
