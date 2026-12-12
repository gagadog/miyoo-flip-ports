#!/bin/bash
cd /home/wang/portmaster-unity/runtime/host || exit 1
grep -n "SDL_GL_SwapWindow\|eglSwapBuffers\|SwapWindow" display_sdl.c display.c | head -20
echo ====
grep -n "void display_present_rotated" -A 30 display.c | head -50
