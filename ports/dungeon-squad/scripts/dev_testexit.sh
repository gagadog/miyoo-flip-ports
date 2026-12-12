#!/bin/sh
# start the virtual pad (it writes its node to /tmp/vpad), then a watcher against that node
rm -f /tmp/vpad
python3 /data/local/tmp/vpad.py > /tmp/vpad.log 2>&1 &
i=0
while [ ! -s /tmp/vpad ] && [ $i -lt 50 ]; do sleep 0.2; i=$((i+1)); done
node=$(cat /tmp/vpad 2>/dev/null)
echo "node=$node"
[ -n "$node" ] || { cat /tmp/vpad.log; exit 1; }
PAD_EVENT="$node" python3 /mnt/sdcard/App/DungeonSquad/exitwatch.py > /tmp/ew.log 2>&1 &
sleep 14
echo "--- host after combo: $(pidof ua_host64)"
echo "--- watcher log:"; cat /tmp/ew.log
