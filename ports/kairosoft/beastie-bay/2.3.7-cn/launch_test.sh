#!/bin/sh
# Beastie Bay / Mujin 2.3.7 (Unity 2022.3.62f2, IL2CPP arm64)
# Miyoo Flip stock OS personal port.
APP=/mnt/SDCARD/App/Mujin237
BASE=$APP/arm64
cd "$APP" || exit 1

export HOME="$APP/home"
export SDL_VIDEODRIVER=kmsdrm
export SDL_AUDIODRIVER=alsa
export LD_LIBRARY_PATH="$BASE/lib:/mnt/SDCARD/pyui/lib:/usr/lib:/usr/lib32${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export SDL_GAMECONTROLLERCONFIG_FILE="${SDL_GAMECONTROLLERCONFIG_FILE:-/mnt/SDCARD/App/PortMaster/gamecontrollerdb.txt}"

export UA_SCRIPTING=il2cpp
export UA_PAD_NAME="Xbox Wireless Controller"
export UA_DATA_DIR=/mnt/sdcard/Android/data/net.kairosoft.android.mujin_en/files237

export UA_POINTER=touch
export UA_POINTER_SHOTS=1
export UA_POINTER_START="0.61/0.785"
export UA_POINTER_MOVE=lstick
export UA_POINTER_SPEED=2
export UA_POINTER_BUTTONS="x:left"
export UA_KEYMAP="up:up,down:down,left:left,right:right,a:enter,b:back,guide:back"

EXITWATCH=$APP/exitwatch.py
WATCHPID=""
if [ -f "$EXITWATCH" ]; then
    ( sleep 4; exec python3 "$EXITWATCH" >>"$APP/exitwatch.log" 2>&1 ) &
    WATCHPID=$!
fi

mkdir -p "$HOME"
chmod +x "$BASE/ua_host64"
: > "$APP/run.log"
echo "=== Mujin237 $(date) ===" >> "$APP/run.log"
LD_PRELOAD="$BASE/lib/libsigshim.so" "$BASE/ua_host64" "$BASE" >> "$APP/run.log" 2>&1
RC=$?
if [ -n "$WATCHPID" ]; then kill "$WATCHPID" 2>/dev/null; fi
for p in $(pgrep -f exitwatch.py); do kill "$p" 2>/dev/null; done
echo "=== Mujin237 exit rc=$RC $(date) ===" >> "$APP/run.log"
sync
exit "$RC"
