#!/bin/bash
cd /home/wang/portmaster-unity/runtime/host || exit 1
echo "== any mouse in the host:"
grep -rni "mouse" *.c *.h | head -30
echo "== UA_POINTER modes:"
grep -n "UA_POINTER\b" pointer.c input.c | head -20
sed -n '1,40p' pointer.c
