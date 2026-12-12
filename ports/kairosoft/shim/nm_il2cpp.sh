#!/bin/sh
B="/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin"
LIB="/mnt/d/wendang/默认项目/dv2-port/device-stock/App/DungeonVillage2/arm64/lib/libil2cpp.so"
"$B/aarch64-buildroot-linux-gnu-nm" -D "$LIB" | grep -E 'il2cpp_(current_thread_get_frame_at|current_thread_get_stack_depth|format_stack_trace|method_get_name|class_get_name)' 
