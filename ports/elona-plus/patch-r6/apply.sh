#!/bin/sh
set -e
DEST="${1:-/storage/roms/ports/elona_plus}"
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
if [ ! -d "$DEST" ]; then
    echo "elona_plus folder not found: $DEST"
    echo "usage: sh apply.sh /path/to/elona_plus"
    exit 1
fi
if [ ! -f "$DEST/launch.sh" ]; then
    echo "launch.sh not found in $DEST"
    exit 1
fi
cp -f "$DEST/launch.sh" "$DEST/launch.sh.bak" 2>/dev/null || true
cp -f "$HERE/elona_plus/launch.sh" "$DEST/launch.sh"
cp -f "$HERE/elona_plus/compat/bin/elona_launcher" "$DEST/compat/bin/elona_launcher"
cp -f "$HERE/elona_plus/compat/launcher_labels.bmp" "$DEST/compat/launcher_labels.bmp"
cp -f "$HERE/elona_plus/lib/libSDL3.so" "$DEST/lib/libSDL3.so"
cp -f "$HERE/elona_plus/lib/libSDL3.so.0" "$DEST/lib/libSDL3.so.0"
mkdir -p "$DEST/compat/wayland/lib"
cp -f "$HERE/elona_plus/compat/wayland/lib/libSDL3.so" "$DEST/compat/wayland/lib/libSDL3.so"
cp -f "$HERE/elona_plus/compat/wayland/lib/libSDL3.so.0" "$DEST/compat/wayland/lib/libSDL3.so.0"
cp -f "$HERE/elona_plus/mods/radial/native/radial.so" "$DEST/mods/radial/native/radial.so"
chmod +x "$DEST/launch.sh" "$DEST/compat/bin/elona_launcher" 2>/dev/null || true
rm -rf "$DEST/plugins/radial" 2>/dev/null || true
echo "Patch applied to $DEST"
echo "Restart Elona. Launcher now has Resolution Auto and Render GPU/CPU."
