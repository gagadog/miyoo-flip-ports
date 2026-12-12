#!/bin/bash
H="/mnt/d/wendang/默认项目/dv2-port/shim/ua_host_sdk"
strings -n 4 "$H" | grep -nE 'input\.req|INPUT_SCRIPT|INPUT_CLOCK|INPUT_MONKEY|ptr=|script:|tap|press|release|frames' | head -80
echo "=== usage/help strings"
strings -n 10 "$H" | grep -iE 'input script|input\.req|monkey|UA_INPUT' | head -40
