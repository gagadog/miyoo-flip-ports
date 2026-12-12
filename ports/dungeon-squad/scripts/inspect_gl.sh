#!/bin/bash
H="/mnt/d/wendang/默认项目/dv2-port/shim/ua_host_sdk"
for k in UA_GL_MEMO UA_GL_RENAME UA_GL_SAMECLEAR UA_GL_DSINVAL UA_GL_SPEC UA_GL_PASS; do
  echo "== $k"
  strings -n 4 "$H" | grep -n -A4 -B2 "^$k$" | head -12
done
