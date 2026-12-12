#!/bin/sh
# WorldBox-on-Flip environment check.
# Run on the handheld (Knulli / ROCKNIX), e.g.:
#   sh device-check.sh > /tmp/device-check.txt 2>&1
#   cat /tmp/device-check.txt

say() { printf '\n== %s ==\n' "$1"; }

say system
uname -a
[ -r /etc/os-release ] && cat /etc/os-release

say bitness
if command -v getconf >/dev/null 2>&1; then getconf LONG_BIT; fi
for f in /lib/ld-linux-aarch64.so.1 /lib64/ld-linux-aarch64.so.1 /lib/ld-linux-armhf.so.3; do
    [ -e "$f" ] && ls -l "$f"
done

say memory
head -5 /proc/meminfo 2>/dev/null

say cpu
grep -m1 -E 'model name|Hardware|Processor' /proc/cpuinfo 2>/dev/null

say storage
df -h / /userdata 2>/dev/null

say ports-dir
for d in /userdata/roms/ports /roms/ports /storage/roms/ports /mmc/MUOS/PortMaster; do
    [ -d "$d" ] && echo "$d"
done

say graphics
ls -l /usr/lib/libmali* /usr/lib/libEGL* /usr/lib/libGLESv2* /usr/lib/libvulkan* 2>/dev/null

say audio-sdl
ls -l /usr/lib/libasound* /usr/lib/libSDL2* 2>/dev/null

say libstdcxx
ls -l /usr/lib/libstdc++* 2>/dev/null

say tools
for t in strace gdb ldd readelf curl wget; do
    if command -v "$t" >/dev/null 2>&1; then
        echo "$t: $(command -v "$t")"
    fi
done

say input
ls -l /dev/input/ 2>/dev/null | head -20

say done
