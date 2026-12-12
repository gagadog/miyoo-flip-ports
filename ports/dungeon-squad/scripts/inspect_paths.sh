#!/bin/bash
H="/mnt/d/wendang/默认项目/dv2-port/shim/ua_host_sdk"
strings -n 5 "$H" | grep -nE 'getPackageCodePath|packageCodePath|sourceDir|publicSourceDir|dataPath|getDataDir|getFilesDir|getExternalFilesDir|base\.apk|/data/app' | head -40
echo "== native data path strings"
strings -n 8 "$H" | grep -iE 'apk path|code path|data path|obb' | head -30
