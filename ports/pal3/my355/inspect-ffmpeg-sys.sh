#!/bin/bash
grep -n -E 'FFMPEG_DIR|pkg_config|PKG_CONFIG|vcpkg|build_from_source|env::var' "$HOME/rust-ffmpeg/sys/build.rs" | head -80
echo ---
grep -n -E 'fn main|fn build|fn find|fn fetch' "$HOME/rust-ffmpeg/sys/build.rs" | head -30
