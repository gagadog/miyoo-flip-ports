#!/bin/bash
H="/mnt/d/wendang/默认项目/dv2-port/shim/ua_host_sdk"
strings -n 4 "$H" | grep -n -B15 -A45 -E '^ptr=$|input\.req|script: unknown button'
