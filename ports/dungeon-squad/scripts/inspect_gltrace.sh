#!/bin/bash
H="/mnt/d/wendang/默认项目/dv2-port/shim/ua_host_sdk"
for k in UA_GL_TRACE UA_GL_TRACE_START UA_GL_TRACE_DRAWS UA_GL_TRACE_GPU UA_FRAME_HASH UA_PIC_TEST_PIXEL; do
  echo "== $k"
  strings -n 4 "$H" | grep -n -B3 -A6 "^$k$" | head -16
done
