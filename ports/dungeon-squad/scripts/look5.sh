#!/bin/bash
cd /home/wang/portmaster-unity/runtime/host || exit 1
sed -n '630,700p' ua_host.c
