#!/bin/bash
set -u
ROOT="/mnt/d/wendang/默认项目"
cd "$ROOT/dm-port/work/apk_raw" || exit 1

echo "== weird asset dirs"
for d in assets/7TXDNbSeQWYtUcGr assets/aa assets/JDBVM14EKECA9g9i; do
  echo "-- $d"
  ls -la "$d" 2>&1 | head -8
done

echo "== Managed tree"
ls assets/bin/Data/Managed/Metadata
ls -l assets/bin/Data/Managed/Metadata
echo "== ScriptingAssemblies tail"
tail -c 300 assets/bin/Data/ScriptingAssemblies.json
echo
echo "== APK top-level asset files"
ls -la assets | head -30
echo "== AVConfig"
head -c 500 assets/AVConfig.json 2>/dev/null
echo
