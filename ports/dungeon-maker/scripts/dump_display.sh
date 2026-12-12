#!/bin/bash
H="/mnt/d/wendang/默认项目/dv2-port/shim/ua_host_sdk"
echo "== render scale / window / aspect"
strings -n 5 "$H" | grep -iE 'render_scale|RENDER_SCALE|window|letterbox|black bar|aspect|screen size|scaled to' | head -60
