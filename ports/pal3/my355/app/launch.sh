#!/bin/sh
# Launcher for the Miyoo Flip stock UI.
#
# This script is executed by /usr/miyoo/bin/runmiyoo.sh (as
# /tmp/cmd_to_run.sh) AFTER MainUI has exited and released DRM. When this
# script returns, runmiyoo.sh automatically starts MainUI again. Do NOT
# kill/start MainUI or runmiyoo.sh from here: doing so fights the supervisor
# and leaves the frontend stuck on its loading screen.
APP=/mnt/SDCARD/App/PAL3
LOG="$APP/run.log"
cd "$APP" || exit 1

# Keep all runtime state (config/saves/cache) on the SD card.
export HOME="$APP/home"
mkdir -p "$HOME" "$APP/save"
export YAOBOW_CONFIG="$APP/yaobow.toml"
export SDL_VIDEODRIVER=kmsdrm
export SDL_AUDIODRIVER=alsa
export ALSOFT_DRIVERS=alsa

# Self-contained runtime: prefer the SDL2 copied into the app folder.
if [ -d "$APP/lib" ]; then
    LD_LIBRARY_PATH="$APP/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
    export LD_LIBRARY_PATH
fi

# Font: game-shipped SimSun, full GB2312, minimal bundled UI face, 0.95x size
# (keeps the atlas at 4096x8192 on Mali-G52).
export PAL3_MINIMAL_UI_FONT=1
export PAL3_FONT_SCALE=0.95

# Enable the PAL3 story battle system (combat is opt-in in OpenPAL3; without
# this the SCE CombatBoss commands are skipped and the story auto-advances).
export YAOBOW_PAL3_COMBAT_TRIAL=1

# Performance: pin CPU/GPU/DDR while the game runs (the frontend restores its
# own limits when it comes back).
for c in /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor; do
    echo performance > "$c" 2>/dev/null
done
for g in /sys/class/devfreq/fde60000.gpu/governor /sys/class/devfreq/dmc/governor; do
    [ -w "$g" ] && echo performance > "$g" 2>/dev/null
done

: > "$LOG"
./yaobow >>"$LOG" 2>&1
RC=$?
sync
exit "$RC"
