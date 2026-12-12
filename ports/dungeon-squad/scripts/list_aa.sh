#!/bin/bash
cd "/mnt/d/wendang/默认项目/ds-port/work/apk_raw" || exit 1
echo "== aa dir"
ls -l assets/aa/Android
echo "== resS / resource"
find assets -type f \( -iname '*.resS' -o -iname '*.resource' \) -printf '%s %p\n' | sort -nr | head -20
echo "== all aa files"
find assets/aa -type f -printf '%s %p\n' | sort -nr | head -10
echo "== total"
du -sh assets/aa
