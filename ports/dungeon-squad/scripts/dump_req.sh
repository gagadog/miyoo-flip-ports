#!/bin/bash
H="/mnt/d/wendang/默认项目/dv2-port/shim/ua_host_sdk"
strings -n 4 "$H" | grep -E 'req|\.req' | head -40
