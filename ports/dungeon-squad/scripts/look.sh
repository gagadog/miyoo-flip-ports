#!/bin/bash
cd /home/wang/portmaster-unity/runtime/host || exit 1
grep -n "after(px" gltrace.c | head -20
echo ====
awk '/^static void after\(/,/^}/' gltrace.c
echo ====
grep -n "g_cur_fb" gltrace.c | head -40
