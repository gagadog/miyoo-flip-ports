#!/bin/sh
python3 /mnt/sdcard/App/DungeonSquad/exitwatch.py > /tmp/ew2.log 2>&1 &
p=$!
sleep 3
echo "pid=$p"
ls -l /proc/$p/fd 2>/dev/null
grep -E 'State' /proc/$p/status 2>/dev/null
cat /proc/$p/wchan 2>/dev/null; echo
cat /tmp/ew2.log
kill -9 $p 2>/dev/null
