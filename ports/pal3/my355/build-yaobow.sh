#!/bin/bash
set -e
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck disable=SC1091
source "$HERE/env-cross.sh"

cd "$REPO"

if ! rustup target list --installed | grep -qx "$MY355_TARGET"; then
    echo "== adding rust target $MY355_TARGET =="
    rustup target add "$MY355_TARGET"
fi

echo "== cargo build -p yaobow (my355) =="
cargo build -p yaobow \
    --no-default-features \
    --features my355 \
    --release \
    --target "$MY355_TARGET" \
    "$@"

OUT="$CARGO_TARGET_DIR/$MY355_TARGET/release/yaobow"
echo "== output =="
file "$OUT"
ls -lh "$OUT"
