#!/bin/bash
# Cross-build helper for Miyoo Flip (my355, aarch64, stock Buildroot sysroot).
#
#   wsl -d Ubuntu-24.04 -- bash port/my355/env-cross.sh
#   wsl -d Ubuntu-24.04 -- bash port/my355/build-bringup.sh
#
# Source this file, do not execute it, when you need the environment in a shell.
set -a

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"

# shellcheck disable=SC1091
source "$REPO/../miyoo-sdk/env.sh" >/dev/null

export MY355_TARGET="aarch64-unknown-linux-gnu"
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$HOME/openpal3-target-my355}"

# Rust/cargo live in ~/.cargo/bin in this WSL image.
export PATH="$HOME/.cargo/bin:$PATH"

# Cross C toolchain for crates with build scripts (C/C++ deps).
# Some crates inject x86_64 host flags; wrap the compiler to filter them.
export MY355_REAL_CC="$CC"
export MY355_REAL_CXX="$CXX"
export CC="$HERE/cc-wrapper.sh"
export CXX="$HERE/cxx-wrapper.sh"
export CC_aarch64_unknown_linux_gnu="$CC"
export CXX_aarch64_unknown_linux_gnu="$CXX"
export AR_aarch64_unknown_linux_gnu="$AR"
export CFLAGS_aarch64_unknown_linux_gnu="$CFLAGS"
export CXXFLAGS_aarch64_unknown_linux_gnu="$CXXFLAGS"
# Avoid leaking the aarch64 sysroot into host build scripts.
export CFLAGS=""
export CXXFLAGS=""

# Host-side build scripts (proc macros, psm's stack asm, etc.) must use the
# native compiler, not the aarch64 sysroot.
export HOST_CC="gcc"
export HOST_CXX="g++"
export HOST_CFLAGS=""
export HOST_CXXFLAGS=""
export CC_x86_64_unknown_linux_gnu="gcc"
export CXX_x86_64_unknown_linux_gnu="g++"
export CFLAGS_x86_64_unknown_linux_gnu=""
export CXXFLAGS_x86_64_unknown_linux_gnu=""

# pkg-config: use the target sysroot only, never host .pc files.
export PKG_CONFIG_ALLOW_CROSS=1
export PKG_CONFIG="/usr/bin/pkg-config"
export PKG_CONFIG_SYSROOT_DIR="$MIYOO_SYSROOT"
export PKG_CONFIG_LIBDIR="$MIYOO_SYSROOT/usr/lib/pkgconfig:$MIYOO_SYSROOT/usr/share/pkgconfig"

# FFmpeg 7 minimal build (Bink decoder) and bindgen's libclang.
export FFMPEG_DIR="${FFMPEG_DIR:-$HOME/my355-deps/ffmpeg7}"
export LIBCLANG_PATH="${LIBCLANG_PATH:-/usr/lib/llvm-18/lib}"
# Bindgen needs the host multiarch headers for <stdint.h> etc. when parsing
# the cross FFmpeg headers.
export BINDGEN_EXTRA_CLANG_ARGS="${BINDGEN_EXTRA_CLANG_ARGS:---target=aarch64-linux-gnu --sysroot=$MIYOO_SYSROOT}"

export CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_LINKER="$CC"
export RUSTFLAGS="${RUSTFLAGS:-} -C link-arg=--sysroot=$MIYOO_SYSROOT -C link-arg=-Wl,-rpath-link,$MIYOO_SYSROOT/lib:$MIYOO_SYSROOT/usr/lib -L native=$HOME/my355-deps/lib64 -C link-arg=-lm -C link-arg=-lpthread"

set +a
