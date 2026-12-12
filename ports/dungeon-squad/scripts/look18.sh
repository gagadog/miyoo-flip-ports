#!/bin/bash
cd /home/wang/portmaster-unity/runtime/host || exit 1
awk '/^static void screenshot\(void\)/,/^}/' frames.c
echo ====
grep -n "g_shot_req\|shot.req" frames.c | head
