#!/bin/bash
cd /home/wang/portmaster-unity/runtime/host || exit 1
sed -n '100,215p' display_sdl.c
