#!/bin/bash
cd /home/wang/portmaster-unity/runtime/host || exit 1
sed -n '1,60p' glrec.c
echo ====
grep -n "g_mode = \|UA_GL_REC" glrec.c | head -30
