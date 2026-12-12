#!/bin/bash
REAL="${MY355_REAL_CXX:?MY355_REAL_CXX not set}"
args=()
for a in "$@"; do
    case "$a" in
        -m64|-m32|-march=x86-64*|-mtune=x86-64*|-march=core*|-mtune=generic)
            ;;
        *)
            args+=("$a")
            ;;
    esac
done
exec "$REAL" "${args[@]}"
