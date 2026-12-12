#!/bin/bash
# Open the Elona settings UI from the ports list.
set -u
SELF_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
GAMEDIR="$SELF_DIR/elona_plus"
if [ ! -d "$GAMEDIR" ]; then
    echo "elona_plus folder not found next to this script: $GAMEDIR"
    sleep 3
    exit 1
fi
exec "$GAMEDIR/settings.sh" "$@"
