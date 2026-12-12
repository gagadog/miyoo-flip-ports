#!/bin/bash
# Open the Elona settings UI (resolution / radial menu / language), then exit.
set -u
GAMEDIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
: > "$GAMEDIR/settings-only"
exec "$GAMEDIR/launch.sh" "$@"
