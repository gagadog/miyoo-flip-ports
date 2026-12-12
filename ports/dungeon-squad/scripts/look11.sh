#!/bin/bash
cd /home/wang/portmaster-unity/runtime/host || exit 1
grep -n "int display_\|void display_\|width\|height" display.h | head -30
