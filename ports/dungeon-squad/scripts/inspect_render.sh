#!/bin/bash
cd "/mnt/d/wendang/默认项目/ds-port/work/apk_raw" || exit 1
echo "== boot.config"
cat assets/bin/Data/boot.config
echo "== render pipeline strings"
strings -n 10 assets/bin/Data/data.unity3d | grep -iE 'Universal Render|URP|Lightweight|PostProcess|com\.unity\.render' | sort -u | head -15
strings -n 10 assets/bin/Data/sharedassets0.resource | grep -iE 'Universal Render|URP|Lightweight' | sort -u | head -5
echo "== graphics api strings"
strings -n 8 lib/arm64-v8a/libunity.so | grep -iE 'vulkan|gles3' | head -10
echo "== aa bundles"
ls -l assets/aa/Android | head -20
