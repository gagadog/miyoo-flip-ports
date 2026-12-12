#!/bin/bash
SDK="/mnt/d/wendang/默认项目/miyoo-sdk"
F="$SDK/Miyoo Flip SDK/libmali/lib/aarch64-linux-gnu/libmali-bifrost-g52-g13p0-gbm.so"
echo "== icd syms"
readelf --dyn-syms -W "$F" 2>/dev/null | grep -iE 'icd|vulkan|vkCreate|vkEnumerate' | head -20
echo "== all global defined symbols (sample)"
readelf --dyn-syms -W "$F" 2>/dev/null | awk '$7 != "UND" {print $8}' | sort -u | head -40
echo "== strings vk"
strings "$F" | grep -iE 'vkCreateInstance|vk_icdGetInstanceProcAddr|vkEnumerateInstanceExtensionProperties|VK_ICD_FILENAMES' | head -10
echo "== needs"
readelf -d -W "$F" 2>/dev/null | grep NEEDED | head
