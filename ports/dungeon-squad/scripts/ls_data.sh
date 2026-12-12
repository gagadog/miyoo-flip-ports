#!/bin/bash
python3 - <<'EOF'
import UnityPy, os, collections
base = "/mnt/d/wendang/默认项目/ds-port/build/app/App/DungeonSquad/arm64/assets/bin/Data"
print("exists:", os.path.exists(base))
for f in sorted(os.listdir(base))[:20]:
    p = os.path.join(base, f)
    print("%10d  %s" % (os.path.getsize(p), f))
EOF
