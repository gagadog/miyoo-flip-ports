#!/bin/bash
set -u
ROOT="/mnt/d/wendang/默认项目"
cd "$ROOT" || exit 1
for h in dv2-port/shim/ua_host_sdk worldbox-port/device-stock/App/WorldBox/arm64/ua_host64; do
  echo "===== $h"
  readelf -d "$h" 2>/dev/null | grep NEEDED
  echo "-- env vars"
  strings -n 4 "$h" | grep -E '^UA_[A-Z_]+' | sort -u | head -60
  echo "-- rotate/orient"
  strings -n 4 "$h" | grep -iE 'rotat|orient|portrait|landscape' | head -20
  echo "-- il2cpp/version"
  strings -n 6 "$h" | grep -iE 'scripting|il2cpp|mono|Unity 20|2021|2018' | head -20
done
