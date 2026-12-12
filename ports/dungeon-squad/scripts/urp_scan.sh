#!/bin/bash
python3 - <<'EOF'
import UnityPy, collections
p = "/mnt/d/wendang/默认项目/ds-port/build/app/App/DungeonSquad/arm64/assets/bin/Data/data.unity3d"
env = UnityPy.load(p)
cnt = collections.Counter()
mb = []
for o in env.objects:
    cnt[o.type.name] += 1
    if o.type.name == "MonoBehaviour":
        mb.append(o)
print("objects:", sum(cnt.values()), "MonoBehaviours:", len(mb))
for k, v in cnt.most_common(12):
    print("  %-28s %d" % (k, v))
names = collections.Counter()
for o in mb[:4000]:
    try:
        d = o.read()
        s = d.m_Script.read()
        names[s.m_Name] += 1
    except Exception as e:
        names["<unreadable>"] += 1
print("scripts (first page):")
for k, v in names.most_common(20):
    print("  %-40s %d" % (k, v))
EOF
