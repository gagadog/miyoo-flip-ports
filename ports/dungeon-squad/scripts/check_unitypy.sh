#!/bin/bash
python3 - <<'EOF'
try:
    import UnityPy
    print("UnityPy", UnityPy.__version__)
except Exception as e:
    print("no UnityPy:", e)
EOF
ls -L "/mnt/d/wendang/默认项目/ds-port/build/app/App/DungeonSquad/arm64/" | head -20
