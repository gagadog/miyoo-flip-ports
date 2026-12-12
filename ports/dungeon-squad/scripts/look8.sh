#!/bin/bash
cd /home/wang/portmaster-unity/runtime/host || exit 1
grep -n "SwapBuffers" *.c | head -20
echo ====
grep -n "display_present_scaled" display_sdl.c display.c *.h | head
