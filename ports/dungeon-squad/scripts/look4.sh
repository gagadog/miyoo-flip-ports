#!/bin/bash
cd /home/wang/portmaster-unity/runtime/host || exit 1
grep -n "gltrace" ua_host.c
echo ====
grep -n "gltrace" glhooks.c | head
