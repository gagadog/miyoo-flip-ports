#!/bin/bash
H="/mnt/d/wendang/默认项目/dv2-port/shim/ua_host_sdk"
for k in UA_GL_PROBE UA_GL_PROBE_FRAME UA_GL_TRACE_PIXEL UA_PIC_TEST_PIXEL UA_GPU_IDLE; do
  echo "== $k"
  strings -n 4 "$H" | grep -n -B4 -A8 "^$k$" | head -16
done
