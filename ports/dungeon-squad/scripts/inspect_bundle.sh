#!/bin/bash
B="/mnt/d/wendang/默认项目/ds-port/work/apk_raw/assets/aa/Android/defaultlocalgroup_assets_all_ff7175fcd5900886c39222138206abe6.bundle"
echo "== header"
head -c 64 "$B" | xxd | head -4
echo "== asset names"
strings -n 6 "$B" | grep -iE 'spriteatlas|Hero|Monster|UnitSkin|Masin' | head -20
echo "== size"
ls -l "$B"
