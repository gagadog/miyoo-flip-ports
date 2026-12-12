#!/bin/bash
# Some crates (e.g. zstd-sys) let cc-rs append host x86_64 flags even when
# cross-compiling. The Buildroot aarch64 gcc rejects -m64/-march=x86-64, so
# filter those out and delegate to the real cross compiler.
REAL="${MY355_REAL_CC:?MY355_REAL_CC not set}"
args=()
skip_next=0
for a in "$@"; do
    if [ "$skip_next" = 1 ]; then
        skip_next=0
        continue
    fi
    case "$a" in
        -m64|-m32|-march=x86-64*|-mtune=x86-64*|-march=core*|-mtune=generic)
            ;;
        *)
            args+=("$a")
            ;;
    esac
done
exec "$REAL" "${args[@]}"
