#!/bin/bash
# Elona Plus 2.335 - universal ports entry point.
# Put this next to the "elona_plus" folder in your CFW's ports directory.

set -u

SELF_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
GAMEDIR="$SELF_DIR/elona_plus"

if [ ! -d "$GAMEDIR" ]; then
    echo "elona_plus folder not found next to this script: $GAMEDIR"
    sleep 3
    exit 1
fi

exec "$GAMEDIR/launch.sh" "$@"
