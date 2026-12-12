#!/bin/sh
echo "=== fb virtual_size ==="
cat /sys/class/graphics/fb0/virtual_size 2>/dev/null
echo "=== fb modes ==="
cat /sys/class/graphics/fb0/modes 2>/dev/null
echo "=== fb stride ==="
cat /sys/class/graphics/fb0/stride 2>/dev/null
echo "=== drm ==="
ls /sys/class/drm 2>/dev/null
for f in /sys/class/drm/card*/modes; do
  echo "--- $f"
  cat "$f" 2>/dev/null
done
for f in /sys/class/drm/card*/card*/modes; do
  echo "--- $f"
  cat "$f" 2>/dev/null
done
echo "=== host log display lines ==="
grep -a "\[display\]" /mnt/sdcard/App/DungeonVillage2/run.log | head -10
