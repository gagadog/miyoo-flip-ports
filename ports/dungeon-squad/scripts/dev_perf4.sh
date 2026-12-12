#!/bin/sh
for c in /sys/devices/system/cpu/cpu[0-9]*; do
  echo "${c##*/} gov=$(cat $c/cpufreq/scaling_governor) max=$(cat $c/cpufreq/scaling_max_freq) cur=$(cat $c/cpufreq/scaling_cur_freq)"
done
echo "gpu $(cat /sys/class/devfreq/fde60000.gpu/cur_freq 2>/dev/null) / $(cat /sys/class/devfreq/fde60000.gpu/max_freq 2>/dev/null)"
echo "ddr $(cat /sys/class/devfreq/dmc/cur_freq 2>/dev/null) / $(cat /sys/class/devfreq/dmc/max_freq 2>/dev/null)"
