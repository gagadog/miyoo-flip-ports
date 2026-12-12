#!/usr/bin/env python3
import UnityPy

p = "/mnt/d/wendang/默认项目/ds-port/work/apk_raw/assets/bin/Data/data.unity3d"
env = UnityPy.load(p)
for obj in env.objects:
    if obj.type.name != "QualitySettings":
        continue
    d = obj.read()
    for k, v in d.__dict__.items():
        if k.startswith("m_"):
            print(k, v)
