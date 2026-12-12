#!/bin/sh
P=$1
for t in /proc/$P/task/*; do
  n=${t##*/}
  c=$(cat $t/comm 2>/dev/null)
  w=$(cat $t/wchan 2>/dev/null)
  set -- $(cat $t/stat 2>/dev/null)
  echo "$n state=$3 comm=$c wchan=$w"
done
