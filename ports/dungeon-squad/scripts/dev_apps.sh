#!/bin/sh
cd /mnt/sdcard/App || exit 1
for d in *; do
    [ -d "$d" ] || continue
    sz=$(du -sm "$d" 2>/dev/null | cut -f1)
    lbl=""
    [ -f "$d/config.json" ] && lbl=$(grep -o '"label"[^,]*' "$d/config.json" 2>/dev/null | head -1)
    printf '%-24s %6s MB  %s\n' "$d" "$sz" "$lbl"
done
