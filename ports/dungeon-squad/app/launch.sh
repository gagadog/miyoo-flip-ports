#!/bin/sh
# Dungeon Squad 1.08.12 (Unity 2021.3.45f1, IL2CPP arm64) - Miyoo Flip stock OS.
# Personal port. Landscape game shown on the 640x480 panel.
APP=/mnt/SDCARD/App/DungeonSquad
BASE=$APP/arm64
cd "$APP" || exit 1

export HOME="$APP/home"
export SDL_VIDEODRIVER=kmsdrm
export SDL_AUDIODRIVER=alsa
export LD_LIBRARY_PATH="$BASE/lib:/mnt/SDCARD/pyui/lib:/usr/lib:/usr/lib32${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
# PortMaster's gamepad database: the pad naming every port on this device uses
export SDL_GAMECONTROLLERCONFIG_FILE="${SDL_GAMECONTROLLERCONFIG_FILE:-/mnt/SDCARD/App/PortMaster/gamecontrollerdb.txt}"

# real IL2CPP (Unity 2021.3.45f1)
export UA_SCRIPTING=il2cpp
export UA_PAD_NAME="Xbox Wireless Controller"

HOST="$BASE/ua_host64"

# Mali-G52 (Bifrost blob) + URP 2D on this kernel: a frame the game draws into a render target is
# lost unless the tiler is flushed after the draws - glFinish and glFlush do not do it (the blob's
# are no-ops), a read back of the surface does. Each draw is followed by a one-pixel
# glCopyTexSubImage2D into a scratch texture: the whole scene then reaches the screen.
export UA_GL_KEEPREAD=draw
export UA_GL_KEEPFIX=copy
# the host's draw-elision (UA_GL_MEMO) and the other GL optimisation layers assume the target really
# holds what was drawn; with the flush above they must be off
export UA_GL_PLAIN=1

# touch-first game: left stick moves the pointer, A taps. The host reads the pad itself (PortMaster's
# gptokeyb2 takes the pad and sends keys/mouse, which this host does not read).
export UA_POINTER=touch
export UA_POINTER_MOVE=lstick
export UA_POINTER_SPEED=2
export UA_POINTER_BUTTONS="a:left"
export UA_KEYMAP="b:back,guide:back"

# ---- CPU ---------------------------------------------------------------------------------------
# The OS keeps cpu2/cpu3 offline and caps the CPU at 1.1 GHz; frontend_cap.sh puts the cap back
# every 5 s unless /tmp/cpufreq_cap.state exists. Bring the cores up, raise the cap to the SoC's own
# 1.8 GHz, and leave the governor alone so the clock rises only when the game needs it (the flush
# after each draw is CPU bound). Snapshot first; everything is put back when the game is gone.
FREQ_SNAP=/tmp/ds_freq_orig
FREQ_MAX=1800000
CAP_STATE=/tmp/cpufreq_cap.state
rm -f "$FREQ_SNAP"
for i in 0 1 2 3; do
    f=/sys/devices/system/cpu/cpu$i/online
    [ -f "$f" ] && echo "$f $(cat "$f" 2>/dev/null)" >> "$FREQ_SNAP"
done
for p in /sys/devices/system/cpu/cpufreq/policy* /sys/devices/system/cpu/cpu[0-9]*/cpufreq; do
    for f in "$p/scaling_governor" "$p/scaling_min_freq" "$p/scaling_max_freq"; do
        [ -f "$f" ] && echo "$f $(cat "$f" 2>/dev/null)" >> "$FREQ_SNAP"
    done
done

restore_freq() {
    [ -s "$FREQ_SNAP" ] || return 0
    # governor -> min -> max -> online (a max below min is refused by the kernel)
    for k in governor min_freq max_freq online; do
        while read -r f v; do
            case "$f" in
                *$k) [ -n "$v" ] && echo "$v" > "$f" 2>/dev/null ;;
            esac
        done < "$FREQ_SNAP"
    done
    rm -f "$FREQ_SNAP"
    [ "$CAP_OWN" = "1" ] && rm -f "$CAP_STATE" 2>/dev/null
    echo "=== clocks restored $(date) ===" >> "$APP/run.log"
}
trap 'restore_freq' EXIT
trap 'restore_freq; exit 130' INT TERM HUP

CAP_OWN=0
[ -f "$CAP_STATE" ] || { printf 'DungeonSquad %s\n' "$(date)" > "$CAP_STATE" 2>/dev/null && CAP_OWN=1; }
for i in 0 1 2 3; do
    f=/sys/devices/system/cpu/cpu$i/online
    [ -f "$f" ] && [ -w "$f" ] && echo 1 > "$f" 2>/dev/null
done
for c in /sys/devices/system/cpu/cpu[0-9]*/cpufreq; do
    mx=$(cat "$c/cpuinfo_max_freq" 2>/dev/null)
    [ -n "$mx" ] || mx=$FREQ_MAX
    [ "$mx" -gt "$FREQ_MAX" ] 2>/dev/null && mx=$FREQ_MAX
    [ -w "$c/scaling_max_freq" ] && echo "$mx" > "$c/scaling_max_freq" 2>/dev/null
done

# ---- hand over the display and the audio device ----------------------------------------------
# Whatever started us may still hold /dev/dri/card0 or the audio device for a moment; the player
# then gets a black screen or no sound. Wait (3 s at most) for the previous holder to let go.
wait_free_display() {
    n=0
    while [ $n -lt 15 ]; do
        busy=""
        for f in /proc/[0-9]*/fd/*; do
            t=$(readlink "$f" 2>/dev/null) || continue
            case "$t" in
                /dev/dri/card0) busy="card0"; break ;;
                *pcmC0D0p*) busy="pcmC0D0p" ;;
            esac
        done
        [ -z "$busy" ] && return 0
        sleep 0.2
        n=$((n + 1))
    done
    echo "=== still held after 3 s:$busy $(date) ===" >> "$APP/run.log"
    return 0
}

mkdir -p "$HOME"
chmod +x "$HOST"
wait_free_display

# ---- quit: Select+Start ------------------------------------------------------------------------
# PortMaster's gptokeyb2 would be the standard way, but on this build its hotkey never fires on the
# built-in pad; this reads the pad's raw button codes instead and kills the host, which works even
# when the game is stuck.
EXITWATCH=$APP/exitwatch.py
WATCHPID=""
if [ -f "$EXITWATCH" ]; then
    ( sleep 4; exec python3 "$EXITWATCH" >>"$APP/exitwatch.log" 2>&1 ) &
    WATCHPID=$!
fi

: > "$APP/run.log"
echo "=== DungeonSquad $(date) ===" >> "$APP/run.log"
"$HOST" "$BASE" >> "$APP/run.log" 2>&1
RC=$?
if [ -n "$WATCHPID" ]; then kill "$WATCHPID" 2>/dev/null; fi
for p in $(pgrep -f exitwatch.py); do kill "$p" 2>/dev/null; done
echo "=== DungeonSquad exit rc=$RC $(date) ===" >> "$APP/run.log"
restore_freq
sync
exit "$RC"
