#!/bin/bash
cd /home/wang/portmaster-unity/runtime/host || exit 1
sed -n '1,40p' threads.c
echo ====
grep -n "UA_NICE\|UA_AFFINITY" threads.c | head -20
