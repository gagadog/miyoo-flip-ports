#!/bin/bash
H="/mnt/d/wendang/默认项目/dv2-port/shim/ua_host_sdk"
echo "== density/metrics"
strings -n 5 "$H" | grep -iE 'density|xdpi|ydpi|DisplayMetrics|screenWidth|screenHeight|getSize|realSize|smallestScreen' | head -40
echo "== defaults"
strings -n 4 "$H" | grep -E '^(640|480|1280|720|960|540)x?(640|480|1280|720|960|540)?$' | head -20
echo "== screen size logs"
strings -n 8 "$H" | grep -iE 'screen|display' | grep -iE 'width|height|size|metric' | head -30
