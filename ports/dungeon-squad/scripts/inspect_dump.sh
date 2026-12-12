#!/bin/bash
H="/mnt/d/wendang/默认项目/dv2-port/shim/ua_host_sdk"
for k in UA_DUMP_RENDERERS UA_DUMP_RENDERERS_ALL UA_DUMP_TEXTURES UA_DUMP_CAM_OFF UA_DUMP_HERO; do
  echo "== $k"
  strings -n 4 "$H" | grep -n -B2 -A6 "^$k$" | head -16
done
