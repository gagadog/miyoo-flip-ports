#!/bin/bash
set -e
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
SDK="${MIYOO_SDK:-/mnt/d/wendang/默认项目/miyoo-sdk/sdk}"
BIN="${CARGO_TARGET_DIR:-$HOME/openpal3-target-my355}/aarch64-unknown-linux-gnu/release/yaobow"

"$SDK/aarch64-rk3566/bin/aarch64-buildroot-linux-gnu-strip" --strip-unneeded "$BIN"
mkdir -p "$REPO/dist"
cp "$BIN" "$REPO/dist/yaobow"
ls -lh "$REPO/dist/yaobow"
"$SDK/aarch64-rk3566/bin/aarch64-buildroot-linux-gnu-readelf" -d "$REPO/dist/yaobow" | grep NEEDED
