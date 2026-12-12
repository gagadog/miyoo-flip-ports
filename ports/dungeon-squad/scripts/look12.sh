#!/bin/bash
cd /home/wang/portmaster-unity/runtime/host || exit 1
awk '/^static void keep_read\(GLuint fb\)$/,/^}/' gltrace.c
