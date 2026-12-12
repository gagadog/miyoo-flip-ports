#!/bin/bash
cd /home/wang/portmaster-unity/runtime || exit 1
for f in android/build.sh jni/build.sh media/build.sh; do
  echo "===== $f"
  sed -n '1,90p' "$f"
done
