#!/bin/bash
H="/mnt/d/wendang/默认项目/dv2-port/shim/ua_host_sdk"
strings -n 6 "$H" | grep -E '^UA_' | grep -iE 'flip|flush|finish|swap|present|sync|wait|fence|buffer' | sort -u
