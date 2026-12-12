#!/bin/sh
for c in 0 1 2 3; do
    echo ondemand > /sys/devices/system/cpu/cpu$c/cpufreq/scaling_governor 2>/dev/null
    echo 1104000 > /sys/devices/system/cpu/cpu$c/cpufreq/scaling_max_freq 2>/dev/null
done
echo 0 > /sys/devices/system/cpu/cpu2/online 2>/dev/null
echo 0 > /sys/devices/system/cpu/cpu3/online 2>/dev/null
echo 900000000 > /sys/class/devfreq/fde60000.gpu/max_freq 2>/dev/null
echo performance > /sys/class/devfreq/fde60000.gpu/governor 2>/dev/null
echo performance > /sys/class/devfreq/dmc/governor 2>/dev/null
rm -f /tmp/cpufreq_cap.state
echo restored
