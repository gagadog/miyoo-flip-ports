#!/bin/bash
# Minimal FFmpeg 7.1.1 for PAL3 Bink cutscenes on Miyoo Flip (aarch64).
set -e
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
# shellcheck disable=SC1091
source "$REPO/../miyoo-sdk/env.sh" >/dev/null

SRC="$HOME/ffmpeg-7.1.1"
PREFIX="$HOME/my355-deps/ffmpeg7"
REAL_CC="$MIYOO_TOOLCHAIN/bin/aarch64-buildroot-linux-gnu-gcc"
REAL_CXX="$MIYOO_TOOLCHAIN/bin/aarch64-buildroot-linux-gnu-g++"
REAL_AR="$MIYOO_TOOLCHAIN/bin/aarch64-buildroot-linux-gnu-ar"
REAL_STRIP="$MIYOO_TOOLCHAIN/bin/aarch64-buildroot-linux-gnu-strip"

cd "$SRC"
make distclean >/dev/null 2>&1 || true

./configure \
    --prefix="$PREFIX" \
    --enable-cross-compile \
    --arch=aarch64 \
    --target-os=linux \
    --cross-prefix="$MIYOO_TOOLCHAIN/bin/aarch64-buildroot-linux-gnu-" \
    --cc="$REAL_CC" \
    --cxx="$REAL_CXX" \
    --ar="$REAL_AR" \
    --strip="$REAL_STRIP" \
    --sysroot="$MIYOO_SYSROOT" \
    --extra-cflags="--sysroot=$MIYOO_SYSROOT -O2 -fPIC" \
    --extra-ldflags="--sysroot=$MIYOO_SYSROOT" \
    --disable-everything \
    --enable-decoder=bink,binkaudio_rdft,binkaudio_dct \
    --enable-demuxer=bink \
    --enable-protocol=file \
    --enable-swscale \
    --enable-swresample \
    --disable-programs \
    --disable-doc \
    --disable-debug \
    --disable-network \
    --disable-autodetect \
    --disable-shared \
    --enable-static \
    --enable-pic \
    --disable-stripping

make -j"$(nproc)"
make install
ls -lh "$PREFIX/lib/libavcodec.a" "$PREFIX/lib/libavformat.a" "$PREFIX/lib/libavutil.a" "$PREFIX/lib/libswscale.a" "$PREFIX/lib/libswresample.a"
