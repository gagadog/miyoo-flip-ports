#!/bin/bash
cd /home/wang/portmaster-unity/runtime/host || exit 1
sed -n '1000,1189p' gltrace.c
