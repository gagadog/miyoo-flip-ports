#!/usr/bin/env python3
"""Map MonoBehaviours in data.unity3d to their MonoScript class names by
parsing the raw serialized bytes (IL2CPP bundles have no typetree)."""
import struct
import UnityPy

p = "/mnt/d/wendang/默认项目/ds-port/work/apk_raw/assets/bin/Data/data.unity3d"
env = UnityPy.load(p)

scripts = {}
for obj in env.objects:
    if obj.type.name != "MonoScript":
        continue
    try:
        d = obj.read()
        scripts[obj.path_id] = (getattr(d, "m_ClassName", ""), getattr(d, "m_Namespace", ""))
    except Exception:
        pass
print("scripts:", len(scripts))

want = ("Render", "Camera", "Post", "Feature", "Volume", "Fade", "Wipe", "Screen")
seen = {}
for obj in env.objects:
    if obj.type.name != "MonoBehaviour":
        continue
    try:
        raw = obj.get_raw_data()
    except Exception:
        continue
    if len(raw) < 28:
        continue
    spid = struct.unpack_from("<q", raw, 20)[0]
    info = scripts.get(spid)
    if not info:
        continue
    cls, ns = info
    if not any(w.lower() in cls.lower() for w in want):
        continue
    # name string at offset 28
    nlen = struct.unpack_from("<i", raw, 28)[0]
    name = ""
    if 0 < nlen < 200:
        name = raw[32:32 + nlen].decode("utf-8", "ignore")
    seen.setdefault((ns, cls), []).append((obj.path_id, name, len(raw)))
for k, v in sorted(seen.items()):
    print(k, "count", len(v))
    for item in v[:6]:
        print("   ", item)
