#!/bin/bash
H="/mnt/d/wendang/默认项目/dv2-port/shim/ua_host_sdk"
echo "== jar / streaming assets"
strings -n 5 "$H" | grep -iE 'jar:file|android_asset|streamingAssets|UnityWebRequest|uwr|WWW|file://' | head -40
echo "== http trace"
strings -n 5 "$H" | grep -iE 'UA_HTTP|http trace|https?://' | head -30
echo "== asset bundle"
strings -n 5 "$H" | grep -iE 'AssetBundle|LoadFromFile|bundle' | head -30
