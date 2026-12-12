#!/bin/sh
set -e
rm -rf /tmp/pmu-build
cp -a "/mnt/c/Users/wang/AppData/Local/Temp/portmaster-unity-src/portmaster-unity-main" /tmp/pmu-build
rm -rf /tmp/pmu-build/runtime/*/out
ln -sfn /tmp/pmu-build /tmp/pmu-src
ln -sfn "/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566" /tmp/aarch64-sdk
ln -sfn "/mnt/d/wendang/默认项目/dv2-port" /tmp/dv2-port
du -sh /tmp/pmu-build
ls -l /tmp/aarch64-sdk/bin/aarch64-buildroot-linux-gnu-gcc.br_real
bash /tmp/dv2-port/shim/build_ua_sdk.sh
