#!/bin/sh
for p in $(pgrep -f exitwatch.py); do
    echo "exitwatch pid=$p"
    ls -l /proc/$p/fd 2>/dev/null | grep -E 'event|input'
    grep -E '^State' /proc/$p/status 2>/dev/null
    echo "  wchan: $(cat /proc/$p/wchan 2>/dev/null)"
done
echo "host=$(pidof ua_host64)"
