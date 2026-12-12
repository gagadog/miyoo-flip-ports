#!/usr/bin/env python3
import UnityPy

p = "/mnt/d/wendang/默认项目/ds-port/work/apk_raw/assets/bin/Data/data.unity3d"
env = UnityPy.load(p)
print("files:", len(env.files))
for name, f in env.files.items():
    print("file:", name, type(f).__name__)
    if hasattr(f, "externals"):
        print("  externals", len(f.externals))
# look for scene names in the container/objects
import collections
c = collections.Counter()
for obj in env.objects:
    c[obj.type.name] += 1
print(c)
for obj in env.objects:
    if obj.type.name in ("BuildSettings", "SceneSettings"):
        d = obj.read()
        print(obj.type.name, d)
