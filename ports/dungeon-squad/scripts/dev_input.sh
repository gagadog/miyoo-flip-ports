#!/bin/sh
echo "== input devices"
for e in /sys/class/input/event*; do
  n=$(cat $e/device/name 2>/dev/null)
  echo "${e##*/} $n"
done
echo "== processes"
pidof ua_host64
pgrep -f exitwatch.py
echo "== js"
for j in /sys/class/input/js*; do echo "${j##*/} $(cat $j/device/name 2>/dev/null)"; done
