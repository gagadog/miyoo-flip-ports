#!/bin/sh
echo "== loadavg"; cat /proc/loadavg
echo "== cpus"
for c in /sys/devices/system/cpu/cpu[0-9]*; do
  n=${c##*/}
  g=$(cat $c/cpufreq/scaling_governor 2>/dev/null)
  cur=$(cat $c/cpufreq/scaling_cur_freq 2>/dev/null)
  mx=$(cat $c/cpufreq/cpuinfo_max_freq 2>/dev/null)
  mn=$(cat $c/cpufreq/cpuinfo_min_freq 2>/dev/null)
  echo "$n gov=$g cur=$cur min=$mn max=$mx"
done
echo "== devfreq"
for d in /sys/class/devfreq/*; do
  echo "${d##*/} cur=$(cat $d/cur_freq 2>/dev/null) max=$(cat $d/max_freq 2>/dev/null) gov=$(cat $d/governor 2>/dev/null)"
done
echo "== thermal"
for z in /sys/class/thermal/thermal_zone*; do
  echo "${z##*/} $(cat $z/type 2>/dev/null) $(cat $z/temp 2>/dev/null)"
done
echo "== top"
top -b -n 1 | head -12
echo "== proc"
pid=$(pidof ua_host64)
echo "pid=$pid"
cat /proc/$pid/stat 2>/dev/null | awk '{print "utime",$14,"stime",$15,"prio",$18,"nice",$19,"threads",$20}'
grep -E "^Cpus_allowed_list|^voluntary" /proc/$pid/status 2>/dev/null
