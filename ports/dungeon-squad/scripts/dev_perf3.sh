#!/bin/sh
echo "== limits"
for c in /sys/devices/system/cpu/cpu[0-9]*; do
  echo "${c##*/} scaling_max=$(cat $c/cpufreq/scaling_max_freq) scaling_min=$(cat $c/cpufreq/scaling_min_freq) cpuinfo_max=$(cat $c/cpufreq/cpuinfo_max_freq) cur=$(cat $c/cpufreq/scaling_cur_freq)"
done
echo "== raise caps"
for c in /sys/devices/system/cpu/cpu[0-9]*; do
  mx=$(cat $c/cpufreq/cpuinfo_max_freq)
  echo $mx > $c/cpufreq/scaling_max_freq 2>/dev/null
done
for c in /sys/devices/system/cpu/cpu[0-9]*; do
  echo "${c##*/} scaling_max=$(cat $c/cpufreq/scaling_max_freq) cur=$(cat $c/cpufreq/scaling_cur_freq)"
done
echo "== mainui cpu% over 3s"
pid=$(pidof MainUI)
a=$(awk '{print $14+$15}' /proc/$pid/stat)
sleep 3
b=$(awk '{print $14+$15}' /proc/$pid/stat)
echo "MainUI pid=$pid ticks=$((b-a)) over 3s => $(( (b-a) * 100 / 3 / $(nproc) ))% of one core * 100/nproc"
echo "nproc=$(nproc)"
echo "== top 5"
top -b -n 1 | sed -n '1,10p'
