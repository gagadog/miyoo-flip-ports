#!/bin/sh
# remove the duplicate/leftover App entries, keep the newest of each game
for d in "DungeonVillage2" "DungeonSquad8" "Mujin" "Mujin237" "PAL3-backup-gles"; do
    if [ -d "/mnt/sdcard/App/$d" ]; then
        echo "rm -rf /mnt/sdcard/App/$d ($(du -sm "/mnt/sdcard/App/$d" 2>/dev/null | cut -f1) MB)"
        rm -rf "/mnt/sdcard/App/$d"
    fi
done
echo "--- left:"
ls /mnt/sdcard/App
