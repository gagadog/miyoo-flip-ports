#!/bin/bash
set -u
cd "/mnt/d/wendang/默认项目/ds-port/work/apk_raw" || exit 1
echo "== lib dirs"; ls lib
echo "== libs"; find lib -type f -printf '%p %s\n' | sort -k2 -nr | head -20
echo "== assets top"; ls assets | head -25
echo "== bin/Data"; ls assets/bin/Data | head -25
echo "== unity version"
strings -n 6 lib/arm64-v8a/libunity.so 2>/dev/null | grep -m5 -E '^20[0-9]{2}\.[0-9]+\.[0-9]+[a-z][0-9]+'
strings -n 8 assets/bin/Data/globalgamemanagers 2>/dev/null | grep -m5 -E '^20[0-9]{2}\.[0-9]+\.[0-9]+[a-z][0-9]+'
echo "== manifest strings"
strings -el AndroidManifest.xml | grep -m10 -E 'com\.|net\.' 
echo "== metadata"
ls -l assets/bin/Data/Managed/Metadata 2>/dev/null
echo "== scripting assemblies (head)"
head -c 400 assets/bin/Data/ScriptingAssemblies.json 2>/dev/null; echo
