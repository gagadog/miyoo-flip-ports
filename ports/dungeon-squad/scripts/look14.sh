#!/bin/bash
cd /home/wang/portmaster-unity/runtime/host || exit 1
grep -n "g_rtredir && !g_rt" gltrace.c
sed -n "/g_rtredir && !g_rt/,+5p" gltrace.c | head -20
