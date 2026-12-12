#!/bin/sh
APP=/mnt/SDCARD/App/PAL3
LOG="$APP/run.log"
echo "=== PAL3 quick $(date) ===" > "$LOG"
/etc/init.d/S60mainui stop >>"$LOG" 2>&1
sleep 2
killall yaobow >>"$LOG" 2>&1
sleep 1
cd "$APP" || exit 1
export HOME="$APP/home"
export YAOBOW_CONFIG="$APP/yaobow.toml"
export SDL_VIDEODRIVER=kmsdrm
export SDL_AUDIODRIVER=alsa
export ALSOFT_DRIVERS=alsa
[ -d "$APP/lib" ] && export LD_LIBRARY_PATH="$APP/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
# SimSun + full GB2312, minimal UI face, 0.95x size (fits 4096x8192).
export PAL3_MINIMAL_UI_FONT=1
export PAL3_FONT_SCALE=0.95
export YAOBOW_LOG=info
for c in /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor; do echo performance > "$c" 2>/dev/null; done
for g in /sys/class/devfreq/fde60000.gpu/governor /sys/class/devfreq/dmc/governor; do [ -w "$g" ] && echo performance > "$g" 2>/dev/null; done
timeout 80 ./yaobow >>"$LOG" 2>&1
echo "rc=$?" >>"$LOG"
sync
