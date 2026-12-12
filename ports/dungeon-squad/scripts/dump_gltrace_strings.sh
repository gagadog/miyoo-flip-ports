#!/bin/bash
H="/mnt/d/wendang/默认项目/dv2-port/shim/ua_host_sdk"
strings -n 6 "$H" | grep -n -iE '^\[gl\]|gl trace|trace' | head -40
