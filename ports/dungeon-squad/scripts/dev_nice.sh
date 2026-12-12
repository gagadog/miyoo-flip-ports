#!/bin/sh
pid=$(pidof ua_host64)
echo "pid=$pid"
echo "-- before"
grep -aE 'fps|keep\]' /mnt/sdcard/App/DungeonSquad/run.log | tail -2
i=0
for t in /proc/$pid/task/*; do
  tid=${t##*/}
  renice -n -5 -p $tid >/dev/null 2>&1 && i=$((i+1))
done
echo "reniced $i threads to -5"
sleep 12
echo "-- after"
grep -aE 'fps|keep\]' /mnt/sdcard/App/DungeonSquad/run.log | tail -2
