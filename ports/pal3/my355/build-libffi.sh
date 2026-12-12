#!/bin/bash
# Build a static libffi for the Miyoo Flip sysroot.
# The bundled libffi-sys configure recurses when its builddir option is used,
# so we build the same libffi source in-tree once and let libffi-sys link it.
set -e

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
# shellcheck disable=SC1091
source "$REPO/../miyoo-sdk/env.sh" >/dev/null

SRC="$HOME/.cargo/registry/src/index.crates.io-1949cf8c6b5b557f/libffi-sys-4.2.2/libffi"
WORK="$HOME/libffi-my355"
PREFIX="$HOME/my355-deps"
REAL_CC="$MIYOO_TOOLCHAIN/bin/aarch64-buildroot-linux-gnu-gcc"
REAL_AR="$MIYOO_TOOLCHAIN/bin/aarch64-buildroot-linux-gnu-ar"

if [ ! -d "$SRC" ]; then
    echo "libffi source not found: $SRC" >&2
    exit 1
fi

rm -rf "$WORK"
mkdir -p "$WORK" "$PREFIX"
cp -a "$SRC"/. "$WORK"/
cd "$WORK"
# libffi's configure re-execs itself into a subdir unless config.status
# already exists. A placeholder makes it configure in-tree; the real
# config.status is written at the end.
touch config.status

CFLAGS="--sysroot=$MIYOO_SYSROOT -O2 -fPIC" \
LDFLAGS="--sysroot=$MIYOO_SYSROOT" \
./configure \
    --srcdir=. \
    --host=aarch64-unknown-linux-gnu \
    --prefix="$PREFIX" \
    --disable-shared \
    --enable-static \
    --disable-docs \
    CC="$REAL_CC" \
    AR="$REAL_AR"

make -j"$(nproc)"
make install
ls -lh "$PREFIX/lib/libffi.a"
