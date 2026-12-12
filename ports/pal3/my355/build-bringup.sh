#!/bin/bash
set -e
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck disable=SC1091
source "$HERE/env-cross.sh"

cd "$HERE/bringup"

if ! rustup target list --installed | grep -qx "$MY355_TARGET"; then
    echo "== adding rust target $MY355_TARGET =="
    rustup target add "$MY355_TARGET"
fi

echo "== cargo build =="
cargo build --release --target "$MY355_TARGET"

OUT="$CARGO_TARGET_DIR/$MY355_TARGET/release/my355-bringup"
echo "== output =="
file "$OUT"
"$STRIP" --strip-unneeded "$OUT" 2>/dev/null || true
ls -lh "$OUT"
