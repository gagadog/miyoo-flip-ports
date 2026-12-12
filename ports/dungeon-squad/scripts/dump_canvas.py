#!/usr/bin/env python3
import UnityPy

p = "/mnt/d/wendang/默认项目/ds-port/work/apk_raw/assets/bin/Data/data.unity3d"
env = UnityPy.load(p)
n = 0
for obj in env.objects:
    if obj.type.name == "CanvasGroup":
        d = obj.read()
        print("CanvasGroup", obj.path_id, "alpha", d.m_Alpha, "interactable", d.m_Interactable,
              "blocks", d.m_BlocksRaycasts)
        n += 1
    if obj.type.name == "Canvas":
        d = obj.read()
        print("Canvas", obj.path_id, "enabled", getattr(d, "m_Enabled", "?"),
              "sortOrder", d.m_SortingOrder)
print("groups", n)
