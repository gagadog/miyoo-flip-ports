#!/bin/bash
set -e
rm -rf "$HOME/rust-ffmpeg"
for u in \
  "https://ghproxy.net/https://github.com/dontpanic92/rust-ffmpeg.git" \
  "https://gitclone.com/github.com/dontpanic92/rust-ffmpeg.git" \
  "https://github.com/dontpanic92/rust-ffmpeg.git"
do
  echo "TRY: $u"
  if git clone --depth 1 -b yaobow2 "$u" "$HOME/rust-ffmpeg" >>/tmp/clone-ffmpeg.log 2>&1; then
    echo "OK: $u"
    break
  fi
done
ls "$HOME/rust-ffmpeg" | head
