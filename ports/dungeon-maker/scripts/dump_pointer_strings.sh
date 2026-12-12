#!/bin/bash
H="/mnt/d/wendang/默认项目/dv2-port/shim/ua_host_sdk"
strings -n 4 "$H" | grep -n -B8 -A12 -E '^UA_POINTER_START$|^UA_POINTER_TOGGLE$|^UA_POINTER_HIDE$|^UA_POINTER_CURSOR$|^UA_POINTER_SIZE$'
