#!/bin/bash
H="/mnt/d/wendang/默认项目/dv2-port/shim/ua_host_sdk"
strings -n 4 "$H" | grep -n -B12 -A6 'glpass\]' | head -60
echo "==== all UA_GL envs"
strings -n 6 "$H" | grep -E '^UA_GL' | sort -u
