#!/usr/bin/env python3
"""Revert to the stable state: only the Billing init patch."""
import os
import shutil

ROOT = "/mnt/d/wendang/默认项目/ds-port"
SRC = os.path.join(ROOT, "work/apk_raw/lib/arm64-v8a/libil2cpp.so")
DST = os.path.join(ROOT, "build/app/App/DungeonSquad/arm64/lib/libil2cpp.so")
RET = b"\xc0\x03\x5f\xd6"
IAP = 0x2069670

shutil.copyfile(SRC, DST)
with open(DST, "r+b") as f:
    f.seek(IAP)
    f.write(RET)
print("iap-only patch restored")
