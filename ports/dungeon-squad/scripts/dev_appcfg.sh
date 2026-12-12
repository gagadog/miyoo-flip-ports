#!/bin/sh
for d in "Mujin" "Mujin237" "开拓神秘岛" "DungeonVillage2" "DungeonVillage2CN" "slot"; do
    echo "== $d"
    cat "/mnt/sdcard/App/$d/config.json" 2>/dev/null | head -10
    echo
done
