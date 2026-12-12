#!/bin/bash
set -u
H="/mnt/d/wendang/默认项目/dv2-port/shim/ua_host_sdk"
echo "== asset/apk handling"
strings -n 5 "$H" | grep -iE 'android_asset|\.apk|AssetManager|assets/' | head -40
echo "== rotate/aspect docs"
strings -n 5 "$H" | grep -E 'UA_ROTATE|UA_ASPECT|UA_DISPLAY|UA_FB_' -A0 | head -40
echo "== usage"
strings -n 8 "$H" | grep -iE 'usage|ua_host' | head -20
echo "== scripting mode"
strings -n 5 "$H" | grep -iE 'UA_SCRIPTING|il2cpp|libil2cpp' | head -30
