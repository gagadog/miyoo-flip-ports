#!/bin/sh
echo "== online"
for c in /sys/devices/system/cpu/cpu[0-9]*; do
  f=$c/online
  if [ -f $f ]; then echo "${c##*/} online=$(cat $f)"; else echo "${c##*/} online=(core)"; fi
done
echo "== cpuinfo"
grep -c processor /proc/cpuinfo
echo "== present"
cat /sys/devices/system/cpu/present 2>/dev/null
cat /sys/devices/system/cpu/possible 2>/dev/null
