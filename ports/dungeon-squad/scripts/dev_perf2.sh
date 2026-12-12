#!/bin/sh
# kill leftovers of earlier input experiments
for p in $(pgrep -f uinput_pad.py); do echo "kill $p"; kill -9 "$p" 2>/dev/null; done
echo "== governors before"
for c in /sys/devices/system/cpu/cpu[0-9]*; do echo "${c##*/} $(cat $c/cpufreq/scaling_governor)"; done
echo performance > /sys/devices/system/cpu/cpufreq/policy0/scaling_governor 2>/dev/null
for c in /sys/devices/system/cpu/cpu[0-9]*; do echo performance > $c/cpufreq/scaling_governor 2>/dev/null; done
echo "== governors after"
for c in /sys/devices/system/cpu/cpu[0-9]*; do
  echo "${c##*/} gov=$(cat $c/cpufreq/scaling_governor) cur=$(cat $c/cpufreq/scaling_cur_freq)"
done
echo "== mainui"
pid=$(pidof MainUI); echo "MainUI pid=$pid"
[ -n "$pid" ] && cat /proc/$pid/stat | awk '{print "utime",$14,"stime",$15}'
