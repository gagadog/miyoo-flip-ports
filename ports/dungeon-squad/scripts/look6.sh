#!/bin/bash
cd /home/wang/portmaster-unity/runtime/host || exit 1
grep -n "gltrace_frame\|glmemo_frame" frames.c glpresent.c ua_host.c | head -20
echo ====
sed -n '440,500p' frames.c
