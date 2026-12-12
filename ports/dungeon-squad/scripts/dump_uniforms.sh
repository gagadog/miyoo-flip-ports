#!/bin/bash
H="/mnt/d/wendang/默认项目/dv2-port/shim/ua_host_sdk"
strings -n 4 "$H" | grep -n -B6 -A10 'UA_GL_TRACE_UNIFORMS\|UA_GL_TRACE_UHASH'
