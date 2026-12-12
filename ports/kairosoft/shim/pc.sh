#!/bin/sh
P=$1
T=$2
for i in 1 2 3 4 5; do
  set -- $(cat /proc/$P/task/$T/stat 2>/dev/null)
  echo "state=$3 pc=$30 sp=$31"
  cat /proc/$P/task/$T/syscall 2>/dev/null
  sleep 1
done
