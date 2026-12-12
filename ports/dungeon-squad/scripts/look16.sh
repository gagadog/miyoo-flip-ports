#!/bin/bash
cd /home/wang/portmaster-unity/runtime/host || exit 1
grep -n "runs ended by" -A 20 glmerge.c | head -40
echo ====
grep -n "g_verbose" glmerge.c | head -30
