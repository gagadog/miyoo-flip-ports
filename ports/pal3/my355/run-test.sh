#!/bin/sh
APP=/mnt/SDCARD/App/PAL3
LOG="$APP/run.log"

echo "=== PAL3 test $(date) ===" > "$LOG"

# Hand DRM master to the game.
/etc/init.d/S60mainui stop >>"$LOG" 2>&1
sleep 2
killall yaobow >>"$LOG" 2>&1
sleep 1

cd "$APP" || exit 1
HOME="$APP/home" \
YAOBOW_CONFIG="$APP/yaobow.toml" \
SDL_VIDEODRIVER=kmsdrm \
SDL_AUDIODRIVER=alsa \
ALSOFT_DRIVERS=alsa \
timeout 600 ./yaobow >>"$LOG" 2>&1
RC=$?
echo "rc=$RC" >>"$LOG"
sync
exit "$RC"
