#!/usr/bin/env python3
import UnityPy

p = "/mnt/d/wendang/默认项目/ds-port/work/apk_raw/assets/bin/Data/data.unity3d"
env = UnityPy.load(p)

# find MonoScript class names of interest
script_names = {}
for obj in env.objects:
    if obj.type.name != "MonoScript":
        continue
    try:
        d = obj.read()
        cls = getattr(d, "m_ClassName", "")
        if cls in ("OutGameAdmin", "LoadingAdmin", "TopScreenEffect", "ResourceMgr", "UIMgr"):
            script_names[obj.path_id] = cls
    except Exception:
        pass
print("scripts:", script_names)

for obj in env.objects:
    if obj.type.name != "MonoBehaviour":
        continue
    try:
        d = obj.read()
        s = getattr(d, "m_Script", None)
        if s is None:
            continue
        fp = s.path_id
        if fp in script_names:
            fn = getattr(obj.assets_file, "name", "?")
            print(script_names[fp], "in", fn, "pathid", obj.path_id)
    except Exception:
        pass
