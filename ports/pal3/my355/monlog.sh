#!/bin/sh
LOG=/mnt/SDCARD/App/PAL3/run.log
last=0
while true; do
    n=$(wc -c < "$LOG" 2>/dev/null)
    [ -z "$n" ] && n=0
    if [ "$n" -lt "$last" ]; then last=0; fi
    if [ "$n" -gt "$last" ]; then
        tail -c +$((last + 1)) "$LOG"
        last=$n
    fi
    sleep 1
done
