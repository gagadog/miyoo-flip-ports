#!/bin/sh
BIN=/data/local/tmp/my355-bringup
LOG=/data/local/tmp/bringup.log

echo "=== bring-up $(date) ===" > "$LOG"

# Give the DRM master back to us. MainUI owns card0 while it is running.
/etc/init.d/S60mainui stop >>"$LOG" 2>&1
sleep 2
ps | grep -E 'MainUI|runmiyoo' >>"$LOG" 2>&1

SDL_VIDEODRIVER=kmsdrm timeout 20 "$BIN" 120 >>"$LOG" 2>&1
RC=$?
echo "rc=$RC" >>"$LOG"

# Always restore the stock UI, even if the test hung or crashed.
/etc/init.d/S60mainui start >>"$LOG" 2>&1
sync
exit "$RC"
