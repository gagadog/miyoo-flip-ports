#!/bin/sh
for i in 2 3; do
  f=/sys/devices/system/cpu/cpu$i/online
  [ -f $f ] && echo 1 > $f 2>/dev/null
done
sleep 1
for c in /sys/devices/system/cpu/cpu[0-9]*; do
  f=$c/online
  if [ -f $f ]; then echo "${c##*/} online=$(cat $f) max=$(cat $c/cpufreq/scaling_max_freq 2>/dev/null) cur=$(cat $c/cpufreq/scaling_cur_freq 2>/dev/null)"; fi
done
echo "nproc=$(nproc)"
