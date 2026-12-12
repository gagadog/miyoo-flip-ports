#!/bin/bash
# Elona Plus 2.335 - universal Ports launcher
#
# Works on ROCKNIX / ArkOS / dArkOS / muOS / Knulli / AmberELEC / JELOS and
# similar CFWs.  The original Miyoo Flip package is left untouched; this script
# only selects the right SDL backend and a writable HOME/config directory.
#
# Optional override files (create next to this script):
#   videodriver.txt   -> wayland | kmsdrm | offscreen | dummy
#   audiodriver.txt   -> alsa | pulseaudio | dummy
#   skip-launcher     -> do not show the settings UI on next start

GAMEDIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
cd "$GAMEDIR" || exit 1

ORIG_HOME="${HOME:-}"

# SD cards (exFAT/FAT) often lose Unix permission bits when the zip is
# extracted on a PC.  Make the files we execute executable again.
chmod +x "$GAMEDIR/bin/elona" "$GAMEDIR/compat/bin/elona_launcher" "$GAMEDIR/settings.sh" 2>/dev/null || true

export HOME="$GAMEDIR/home"
mkdir -p "$HOME" || true

LOG="$GAMEDIR/log.txt"
: > "$LOG" 2>/dev/null || true
exec >>"$LOG" 2>&1

echo "=== Elona Plus ports launcher $(date) ==="
echo "GAMEDIR=$GAMEDIR"
echo "uname=$(uname -a 2>/dev/null)"
echo "HOME=$HOME"

# Wayland clients need XDG_RUNTIME_DIR.  Some frontends strip it.
if [ -z "${XDG_RUNTIME_DIR:-}" ]; then
    if [ -d "/run/user/$(id -u 2>/dev/null || echo 0)" ]; then
        XDG_RUNTIME_DIR="/run/user/$(id -u 2>/dev/null || echo 0)"
        export XDG_RUNTIME_DIR
    fi
fi

# Sway IPC socket (swaymsg needs SWAYSOCK; it is not automatically derived
# from WAYLAND_DISPLAY).
if [ -z "${SWAYSOCK:-}" ]; then
    for s in \
        /run/0-runtime-dir/sway-ipc.*.sock \
        /var/run/0-runtime-dir/sway-ipc.*.sock \
        "${XDG_RUNTIME_DIR:-}/sway-ipc.*.sock"
    do
        [ -S "$s" ] || continue
        SWAYSOCK="$s"
        export SWAYSOCK
        break
    done
fi

# ---------------------------------------------------------------------------
# PortMaster environment (optional)
# ---------------------------------------------------------------------------
PM_CONTROL=""
for d in \
    /opt/system/Tools/PortMaster \
    /opt/tools/PortMaster \
    "${XDG_DATA_HOME:-}/PortMaster" \
    "${ORIG_HOME}/.local/share/PortMaster" \
    "$HOME/.local/share/PortMaster" \
    /roms/ports/PortMaster \
    /roms2/ports/PortMaster \
    /storage/roms/ports/PortMaster \
    /userdata/roms/ports/PortMaster \
    /mnt/mmc/ROMS/Ports/PortMaster
do
    if [ -f "$d/control.txt" ]; then
        PM_CONTROL="$d"
        break
    fi
done

if [ -n "$PM_CONTROL" ]; then
    echo "PortMaster control: $PM_CONTROL"
    # shellcheck disable=SC1090
    . "$PM_CONTROL/control.txt" || true
    if command -v get_controls >/dev/null 2>&1; then
        get_controls || true
    fi
    if [ -n "${sdl_controllerconfig:-}" ]; then
        # PortMaster/ROCKNIX may emit an extended mapping with tokens such as
        # "+leftx:+a0".  SDL expects plain "leftx:a0"; feeding it the extended
        # form gives NaN/garbage right-stick axes and breaks the radial menu.
        case "$sdl_controllerconfig" in
            *"+leftx"*|*"+rightx"*|*"+lefty"*|*"+righty"*)
                clean_cfg=""
                old_ifs="$IFS"
                IFS=','
                for tok in $sdl_controllerconfig; do
                    IFS="$old_ifs"
                    case "$tok" in
                        +*| -*)
                            tok="${tok#+}"; tok="${tok#-}"
                            name="${tok%%:*}"
                            val="${tok#*:}"
                            val="${val#+}"; val="${val#-}"
                            tok="$name:$val"
                            ;;
                        *)
                            name="${tok%%:*}"
                            ;;
                    esac
                    case ",$clean_cfg," in
                        *",$name:"*) : ;;
                        *) clean_cfg="${clean_cfg:+$clean_cfg,}$tok" ;;
                    esac
                    IFS=','
                done
                IFS="$old_ifs"
                sdl_controllerconfig="$clean_cfg"
                echo "controller config: sanitized SDL mapping"
                ;;
        esac
        export SDL_GAMECONTROLLERCONFIG="$sdl_controllerconfig"
        echo "controller config: loaded from PortMaster"
    fi
    # control.txt should not move our HOME/save directory.
    export HOME="$GAMEDIR/home"
    mkdir -p "$HOME" || true
fi

# PortMaster's mapping database is normally enough.  Some older installs are
# missing the generic "retrogame_joypad" GUIDs used by RK3566 handhelds, which
# makes SDL report no gamepad at all (so the game and the radial overlay both
# see no A/B/X/Y).  Add the standard SDL mapping for those GUIDs when absent.
# This is still the normal SDL/PortMaster mapping format, not a custom input
# path; any device already listed in the database is left untouched.
sdl_controllerconfig="${sdl_controllerconfig:-}"
ELONA_PAD_MAP_0300='03009b4d4b4800000111000000010000,retrogame_joypad,platform:Linux,x:b2,a:b1,b:b0,y:b3,back:b8,guide:b10,start:b9,dpleft:b15,dpdown:b14,dpright:b16,dpup:b13,leftshoulder:b4,lefttrigger:b6,rightshoulder:b5,righttrigger:b7,leftstick:b11,rightstick:b12,leftx:a0,lefty:a1,rightx:a2,righty:a3,'
ELONA_PAD_MAP_1900='19009b4d4b4800000111000000010000,retrogame_joypad,platform:Linux,x:b2,a:b1,b:b0,y:b3,back:b8,guide:b10,start:b9,dpleft:b15,dpdown:b14,dpright:b16,dpup:b13,leftshoulder:b4,lefttrigger:b6,rightshoulder:b5,righttrigger:b7,leftstick:b11,rightstick:b12,leftx:a0,lefty:a1,rightx:a2,righty:a3,'
for elona_map in "$ELONA_PAD_MAP_0300" "$ELONA_PAD_MAP_1900"; do
    elona_guid="${elona_map%%,*}"
    case ",$sdl_controllerconfig," in
        *"$elona_guid"*) : ;;
        *) sdl_controllerconfig="$elona_map
$sdl_controllerconfig" ;;
    esac
done
export SDL_GAMECONTROLLERCONFIG="$sdl_controllerconfig"

# ---------------------------------------------------------------------------
# Display backend
# ---------------------------------------------------------------------------
wayland_socket() {
    for d in "${XDG_RUNTIME_DIR:-}" \
             /run/user/"$(id -u 2>/dev/null || echo 0)" \
             /var/run/user/"$(id -u 2>/dev/null || echo 0)" \
             /run/0-runtime-dir \
             /var/run/0-runtime-dir \
             /tmp
    do
        [ -n "$d" ] || continue
        [ -d "$d" ] || continue
        for s in "$d"/wayland-*; do
            [ -S "$s" ] || continue
            XDG_RUNTIME_DIR="$d"
            WAYLAND_DISPLAY="$(basename "$s")"
            export XDG_RUNTIME_DIR WAYLAND_DISPLAY
            return 0
        done
    done
    return 1
}

if [ -f "$GAMEDIR/videodriver.txt" ]; then
    SDL_VIDEODRIVER="$(tr -d '[:space:]' < "$GAMEDIR/videodriver.txt")"
    export SDL_VIDEODRIVER
elif [ -n "${WAYLAND_DISPLAY:-}" ] || wayland_socket; then
    if [ -n "${SDL_VIDEODRIVER:-}" ] && [ "$SDL_VIDEODRIVER" != "wayland" ]; then
        echo "overriding inherited SDL_VIDEODRIVER=$SDL_VIDEODRIVER with wayland"
    fi
    export SDL_VIDEODRIVER=wayland
elif command -v pgrep >/dev/null 2>&1 && pgrep -x sway >/dev/null 2>&1; then
    export SDL_VIDEODRIVER=wayland
elif [ -n "${SDL_VIDEODRIVER:-}" ]; then
    echo "SDL_VIDEODRIVER preset: $SDL_VIDEODRIVER"
elif [ -e /dev/dri/card0 ] || [ -e /dev/dri/card1 ]; then
    export SDL_VIDEODRIVER=kmsdrm
else
    # No display node: let SDL report the real error instead of guessing.
    :
fi

if [ "${SDL_VIDEODRIVER:-}" = "wayland" ]; then
    # Prefer the Wayland-enabled SDL3 shipped in compat/.  The base package's
    # SDL3 is KMSDRM-only, so it cannot open a Wayland window.
    export LD_LIBRARY_PATH="$GAMEDIR/compat/wayland/lib:$GAMEDIR/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
    echo "video: wayland, using compat SDL3"
else
    export LD_LIBRARY_PATH="$GAMEDIR/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
    echo "video: ${SDL_VIDEODRIVER:-auto}, using base SDL3"
fi

# ---------------------------------------------------------------------------
# Audio backend
# ---------------------------------------------------------------------------
if [ -f "$GAMEDIR/audiodriver.txt" ]; then
    SDL_AUDIODRIVER="$(tr -d '[:space:]' < "$GAMEDIR/audiodriver.txt")"
    export SDL_AUDIODRIVER
elif [ -z "${SDL_AUDIODRIVER:-}" ]; then
    # Both the base SDL and the compat SDL include ALSA.  On ROCKNIX the ALSA
    # default goes through PipeWire, so this is the safest default.
    export SDL_AUDIODRIVER=alsa
elif [ "${SDL_AUDIODRIVER}" = "pulseaudio" ] || [ "${SDL_AUDIODRIVER}" = "pulse" ]; then
    if [ "${SDL_VIDEODRIVER:-}" = "wayland" ]; then
        # The compat Wayland SDL is built without PulseAudio; use ALSA.
        export SDL_AUDIODRIVER=alsa
        echo "audio: overriding pulseaudio with alsa (compat SDL has no pulse)"
    fi
fi
echo "audio: ${SDL_AUDIODRIVER:-auto}"

# ---------------------------------------------------------------------------
# GLES/EGL bare-name symlinks
#
# libmain.so has DT_NEEDED "libGLESv2.so" (no version).  Runtime-only CFW
# images often ship only libGLESv2.so.2 / libmali*.so.  Create private
# symlinks inside the port instead of touching the system.
# ---------------------------------------------------------------------------
prepare_gl_bare_names() {
    local gl="/tmp/elona-gl"
    local p created=0
    if ! mkdir -p "$gl" 2>/dev/null; then
        gl="$GAMEDIR/compat/gl"
        mkdir -p "$gl" 2>/dev/null || return 0
    fi

    if [ ! -e "$gl/libGLESv2.so" ]; then
        for p in \
            /usr/lib/libGLESv2.so.2 \
            /usr/lib64/libGLESv2.so.2 \
            /usr/lib/aarch64-linux-gnu/libGLESv2.so.2 \
            /usr/lib/libGLESv2.so.1 \
            /usr/lib/libGLESv2.so \
            /usr/lib/libmali*.so \
            /usr/lib/libMali*.so
        do
            [ -e "$p" ] || continue
            if ln -sf "$p" "$gl/libGLESv2.so" 2>/dev/null || cp -f "$p" "$gl/libGLESv2.so" 2>/dev/null; then
                created=1
            fi
            break
        done
    fi
    if [ ! -e "$gl/libEGL.so" ]; then
        for p in \
            /usr/lib/libEGL.so.1 \
            /usr/lib64/libEGL.so.1 \
            /usr/lib/aarch64-linux-gnu/libEGL.so.1 \
            /usr/lib/libEGL.so \
            /usr/lib/libmali*.so \
            /usr/lib/libMali*.so
        do
            [ -e "$p" ] || continue
            if ln -sf "$p" "$gl/libEGL.so" 2>/dev/null || cp -f "$p" "$gl/libEGL.so" 2>/dev/null; then
                created=1
            fi
            break
        done
    fi
    if [ "$created" = 1 ] || [ -e "$gl/libGLESv2.so" ] || [ -e "$gl/libEGL.so" ]; then
        export LD_LIBRARY_PATH="$gl${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
        echo "gl: using private bare-name symlinks in $gl"
    fi
}
prepare_gl_bare_names

# ---------------------------------------------------------------------------
# Elona environment
# ---------------------------------------------------------------------------
export ELONA_ROOT="$GAMEDIR"
export ELONA_EXT="$GAMEDIR"
export ELONA_INT="$GAMEDIR"

# Do not use the Miyoo-only evdev helper here.  It only recognises the
# "MIYOO Player1" pad and the Miyoo process paths, and would exit immediately
# on normal handhelds.  Standard SDL gamepads / PortMaster gptokeyb are used
# instead.
unset SDL_EVDEV_DEVICES 2>/dev/null || true

# ---------------------------------------------------------------------------
# gptokeyb: exit hotkey only; the game reads the pad itself.
# ---------------------------------------------------------------------------
GPTO_PID=""
start_gptokeyb() {
    if [ -f "$GAMEDIR/no-gptokeyb" ]; then
        echo "gptokeyb: disabled by no-gptokeyb"
        return 0
    fi
    local bin="${GPTOKEYB2:-${GPTOKEYB:-}}"
    if [ -z "$bin" ] && command -v gptokeyb >/dev/null 2>&1; then
        bin="gptokeyb"
    fi
    if [ -z "$bin" ]; then
        return 0
    fi
    echo "gptokeyb: $bin"
    local gptk=""
    if [ -f "$GAMEDIR/elona.gptk" ]; then
        gptk="-c $GAMEDIR/elona.gptk"
        echo "gptokeyb: hotkey config $GAMEDIR/elona.gptk"
    fi
    # $GPTOKEYB2 may be a command line such as
    # "env LD_PRELOAD=... /roms/ports/PortMaster/gptokeyb2 -1".
    # The config adds Select/Guide + Start as a global force-quit hotkey.
    # shellcheck disable=SC2086
    $bin "elona" $gptk >/dev/null 2>&1 &
    GPTO_PID=$!
}

cleanup() {
    if [ -n "${GPTO_PID:-}" ]; then
        kill "$GPTO_PID" 2>/dev/null || true
    fi
    rm -rf /tmp/elona 2>/dev/null || true
    rm -rf /tmp/elona-gl 2>/dev/null || true
    sync 2>/dev/null || true
}
trap cleanup EXIT INT TERM HUP

# ---------------------------------------------------------------------------
# First-run / settings UI
# ---------------------------------------------------------------------------
run_launcher() {
    local launcher="$GAMEDIR/compat/bin/elona_launcher"
    [ -x "$launcher" ] || return 2

    # The launcher expects /mnt/SDCARD/App/Elona.  The compat copy has been
    # patched to /tmp/elona, which we can always create.
    rm -rf /tmp/elona 2>/dev/null || true
    ln -s "$GAMEDIR" /tmp/elona 2>/dev/null || return 2
    if [ ! -e /tmp/elona/assets ]; then
        rm -f /tmp/elona
        return 2
    fi

    echo "=== settings launcher ==="
    "$launcher"
    local rc=$?
    rm -rf /tmp/elona 2>/dev/null || true
    echo "=== settings launcher rc=$rc ==="
    return $rc
}

if [ -f "$GAMEDIR/settings-only" ]; then
    rm -f "$GAMEDIR/settings-only" 2>/dev/null || true
    run_launcher
    exit $?
fi

# The original Miyoo package shows the settings/front-end menu on every
# launch.  Keep that behaviour; create a file named "skip-launcher" to boot
# straight into the game.
if [ ! -f "$GAMEDIR/skip-launcher" ]; then
    run_launcher
    LRC=$?
    if [ "$LRC" -eq 0 ]; then
        sleep 1
    elif [ "$LRC" -ne 2 ] && [ -f "$GAMEDIR/elona.cfg" ]; then
        # The launcher was usable and the user chose "back", so return to the
        # frontend instead of forcing the game to start.
        exit "$LRC"
    else
        # No config was written (launcher unavailable or failed to initialise):
        # fall through and start the game with the defaults.
        echo "settings launcher unavailable/failed (rc=$LRC), starting game with defaults"
    fi
fi

# ---------------------------------------------------------------------------
# Resolution: 640x480 / 800x600 / AUTO (current display)
# ---------------------------------------------------------------------------
detect_display_size() {
    DISP_W=0
    DISP_H=0

    # Wayland / sway
    if [ "${SDL_VIDEODRIVER:-}" = "wayland" ]; then
        if command -v swaymsg >/dev/null 2>&1; then
            local out
            out="$(swaymsg -t get_outputs -r 2>/dev/null | tr -d ' \n' || true)"
            if [ -n "$out" ]; then
                DISP_W="$(printf '%s' "$out" | sed -n 's/.*"current_mode":{[^}]*"width":\([0-9][0-9]*\).*/\1/p' | head -1)"
                DISP_H="$(printf '%s' "$out" | sed -n 's/.*"current_mode":{[^}]*"height":\([0-9][0-9]*\).*/\1/p' | head -1)"
            fi
        fi
        if [ "${DISP_W:-0}" -le 0 ] && command -v wlr-randr >/dev/null 2>&1; then
            local line
            line="$(wlr-randr 2>/dev/null | grep -i 'current' | grep -E '[0-9]+x[0-9]+' | head -1 || true)"
            DISP_W="$(printf '%s' "$line" | sed -n 's/^[ ]*\([0-9][0-9]*\)x\([0-9][0-9]*\).*/\1/p')"
            DISP_H="$(printf '%s' "$line" | sed -n 's/^[ ]*\([0-9][0-9]*\)x\([0-9][0-9]*\).*/\2/p')"
            if [ "${DISP_W:-0}" -le 0 ]; then
                DISP_W="$(printf '%s' "$line" | sed -n 's/.*[Cc]urrent[^0-9]*\([0-9][0-9]*\)x\([0-9][0-9]*\).*/\1/p')"
                DISP_H="$(printf '%s' "$line" | sed -n 's/.*[Cc]urrent[^0-9]*\([0-9][0-9]*\)x\([0-9][0-9]*\).*/\2/p')"
            fi
        fi
    fi

    # X11
    if [ "${DISP_W:-0}" -le 0 ] && command -v xrandr >/dev/null 2>&1; then
        local line
        line="$(xrandr --current 2>/dev/null | grep -m1 '\*' || true)"
        DISP_W="$(printf '%s' "$line" | sed -n 's/^[ ]*\([0-9][0-9]*\)x\([0-9][0-9]*\).*/\1/p')"
        DISP_H="$(printf '%s' "$line" | sed -n 's/^[ ]*\([0-9][0-9]*\)x\([0-9][0-9]*\).*/\2/p')"
    fi

    # DRM / KMS
    if [ "${DISP_W:-0}" -le 0 ]; then
        local f line
        for f in /sys/class/drm/card*-*/modes; do
            [ -r "$f" ] || continue
            line="$(head -n 1 "$f" 2>/dev/null || true)"
            case "$line" in
                [0-9]*x[0-9]*)
                    DISP_W="${line%x*}"
                    DISP_H="${line#*x}"
                    break
                    ;;
            esac
        done
    fi

    # Framebuffer fallback
    if [ "${DISP_W:-0}" -le 0 ] && [ -r /sys/class/graphics/fb0/virtual_size ]; then
        local vs
        vs="$(cat /sys/class/graphics/fb0/virtual_size 2>/dev/null || true)"
        case "$vs" in
            *,*)
                DISP_W="${vs%,*}"
                DISP_H="${vs#*,}"
                ;;
        esac
    fi
}

choose_auto_size() {
    local dw="${DISP_W:-0}" dh="${DISP_H:-0}" w h
    if [ "$dw" -le 0 ] || [ "$dh" -le 0 ]; then
        w=640
        h=480
    else
        # Use the panel/monitor mode directly.  The game renders into a
        # windowW x windowH texture and scales that to the display, so this is
        # the mode that makes an external 720p/1080p monitor look native.
        w="$dw"
        h="$dh"
        # 4K panels are usually not worth the extra fill cost on RK3566.
        if [ "$w" -gt 1920 ] || [ "$h" -gt 1080 ]; then
            w=1920
            h=1080
        fi
        if [ "$w" -lt 640 ] || [ "$h" -lt 480 ]; then
            w=640
            h=480
        fi
    fi
    # The game requires multiples of 4.
    w=$((w / 4 * 4))
    h=$((h / 4 * 4))
    RES_W="$w"
    RES_H="$h"
}

apply_resolution() {
    local mode="$1"
    case "$mode" in
        800) RES_W=800; RES_H=600 ;;
        640) RES_W=640; RES_H=480 ;;
        0|auto|AUTO|"")
            detect_display_size
            choose_auto_size
            ;;
        *)
            # Old elona.cfg files may contain pixel sizes.
            if [ "$mode" -ge 800 ] 2>/dev/null; then
                RES_W=800; RES_H=600
            else
                RES_W=640; RES_H=480
            fi
            ;;
    esac

    local cfg="$GAMEDIR/assets/config.txt"
    if [ -f "$cfg" ]; then
        awk -v w="$RES_W" -v h="$RES_H" '
            /^windowW[.]/ { print "windowW.\t\"" w "\""; next }
            /^windowH[.]/ { print "windowH.\t\"" h "\""; next }
            /^fullscreen[.]/ { print "fullscreen.\t\"1\""; next }
            /^title_dialog[.]/ { print "title_dialog.\t\"0\""; td=1; next }
            { print }
            END { if (!td) print "title_dialog.\t\"0\"" }
        ' "$cfg" > "$cfg.tmp" && mv "$cfg.tmp" "$cfg"
        echo "resolution: mode=${mode:-default} -> ${RES_W}x${RES_H}"
    fi
}

RES_MODE=""
if [ -f "$GAMEDIR/resolution.txt" ]; then
    RES_MODE="$(tr -d '[:space:]' < "$GAMEDIR/resolution.txt")"
elif [ -f "$GAMEDIR/elona.cfg" ]; then
    RES_MODE="$(sed -n 's/^resolution=//p' "$GAMEDIR/elona.cfg" | head -1)"
fi
apply_resolution "${RES_MODE:-640}"

# Render mode: 0/absent = GPU, 1 = CPU (software).  The launcher writes this
# to elona.cfg; the radial plugin applies it at startup through libmain's
# elona_gpu_render_set(0).
RENDER_MODE=""
if [ -f "$GAMEDIR/elona.cfg" ]; then
    RENDER_MODE="$(sed -n 's/^render=//p' "$GAMEDIR/elona.cfg" | head -1)"
fi
case "$RENDER_MODE" in
    1|cpu|CPU|software)
        export ELONA_CPU_RENDER=1
        echo "render: cpu (software)"
        ;;
    *)
        unset ELONA_CPU_RENDER 2>/dev/null || true
        echo "render: gpu"
        ;;
esac

# ---------------------------------------------------------------------------
# Run the game
# ---------------------------------------------------------------------------
chmod +x "$GAMEDIR/bin/elona" 2>/dev/null || true
start_gptokeyb

if command -v pm_platform_helper >/dev/null 2>&1; then
    pm_platform_helper "$GAMEDIR/bin/elona" || true
fi

# Fresh installs: libmain checks /assets/ and would show the Android
# "import assets / click anywhere to skip" splash, which cannot be skipped
# with a gamepad.  The assets in this package are already exported, so make
# assets_need_export() return false and skip the splash entirely.
if [ -f "$GAMEDIR/lib/game_hooks.so" ]; then
    export LD_PRELOAD="$GAMEDIR/lib/game_hooks.so${LD_PRELOAD:+:$LD_PRELOAD}"
    echo "preload: game_hooks.so (skip export splash)"
fi

echo "=== game start $(date) ==="
./bin/elona
RC=$?
echo "=== game exit rc=$RC $(date) ==="

if command -v pm_finish >/dev/null 2>&1; then
    pm_finish || true
fi
exit "$RC"
