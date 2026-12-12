#!/bin/bash
cd /home/wang/portmaster-unity/runtime/host || exit 1
grep -n "glmerge_table\|merge_table\|UA_GL_MERGE" *.c | head -20
echo ====
grep -n "glrec_merge\|merge_" glrec.c | head -20
echo ====
awk '/const so_shim \*glmerge_table/,/^}/' glmerge.c | head -40
