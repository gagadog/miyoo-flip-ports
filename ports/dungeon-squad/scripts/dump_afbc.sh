#!/bin/bash
H="/mnt/d/wendang/默认项目/dv2-port/shim/ua_host_sdk"
strings -n 4 "$H" | grep -iE 'afbc|compressed|linear|tile|tiled|stride|graphicbuffer|gralloc' | head -40
echo "==== env"
strings -n 6 "$H" | grep -E '^UA_' | grep -iE 'afbc|tile|linear|compress' | head
