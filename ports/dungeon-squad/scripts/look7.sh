#!/bin/bash
cd /home/wang/portmaster-unity/runtime/host || exit 1
grep -n "SwapBuffers" glpresent.c | head -20
echo ====
sed -n '1,60p' glpresent.c
