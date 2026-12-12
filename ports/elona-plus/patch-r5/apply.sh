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
cp -f "$HERE/elona_plus/elona.gptk" "$DEST/elona.gptk"
cp -f "$HERE/elona_plus/lib/libSDL3.so" "$DEST/lib/libSDL3.so"
cp -f "$HERE/elona_plus/lib/libSDL3.so.0" "$DEST/lib/libSDL3.so.0"
cp -f "$HERE/elona_plus/lib/game_hooks.so" "$DEST/lib/game_hooks.so"
mkdir -p "$DEST/compat/wayland/lib"
cp -f "$HERE/elona_plus/compat/wayland/lib/libSDL3.so" "$DEST/compat/wayland/lib/libSDL3.so"
cp -f "$HERE/elona_plus/compat/wayland/lib/libSDL3.so.0" "$DEST/compat/wayland/lib/libSDL3.so.0"
cp -f "$HERE/elona_plus/mods/radial/native/radial.so" "$DEST/mods/radial/native/radial.so"
chmod +x "$DEST/launch.sh" 2>/dev/null || true
# force the first-run terms dialog off, preserving the user's other settings
if [ -f "$DEST/assets/config.txt" ]; then
    awk '/^title_dialog[.]/ { print "title_dialog.\t\"0\""; td=1; next } { print } END { if (!td) print "title_dialog.\t\"0\"" }' "$DEST/assets/config.txt" > "$DEST/assets/config.txt.tmp" && mv "$DEST/assets/config.txt.tmp" "$DEST/assets/config.txt"
fi
rm -f "$DEST/skip-launcher" 2>/dev/null || true
rm -rf "$DEST/plugins/radial" 2>/dev/null || true
echo "Patch applied to $DEST"
echo "Restart Elona. PortMaster/SDL controller mapping is now used for the game and the overlay."
