#!/bin/sh
for p in $(pidof gptokeyb2); do kill -9 "$p" 2>/dev/null; done
for p in $(pidof ua_host64); do kill -9 "$p" 2>/dev/null; done
sleep 2
echo "host=$(pidof ua_host64) gptk=$(pidof gptokeyb2)"
