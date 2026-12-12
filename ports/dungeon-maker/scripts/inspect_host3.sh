#!/bin/bash
set -u
H="/mnt/d/wendang/默认项目/dv2-port/shim/ua_host_sdk"
echo "== UA_INPUT_SCRIPT / pointer docs"
strings -n 6 "$H" | grep -iE 'UA_INPUT_SCRIPT|input script|UA_POINTER|pointer' | head -40
echo "== UA_ROTATE context"
strings -n 6 "$H" | grep -iE 'rotate' | head -30
echo "== ua log keywords"
strings -n 6 "$H" | grep -iE '^\[input\]|^\[pointer\]' | head -20
