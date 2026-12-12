#!/bin/bash
cd /home/wang/portmaster-unity/runtime/host || exit 1
grep -n "SDL_MOUSEMOTION\|SDL_MOUSEBUTTON\|mouse" input.c | head -30
echo ====
grep -rn "MOUSEMOTION\|MouseButton" *.c | head -20
