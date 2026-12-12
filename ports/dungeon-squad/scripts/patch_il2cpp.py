#!/usr/bin/env python3
"""Dungeon Squad 1.08.12 libil2cpp patches.

1. PurchaseMgr.InitializePurchasing -> ret (no BillingClient on the host).
2. TopScreenEffect.SetSceneChange(name) -> SceneManager.LoadSceneAsync(name),
   skipping the screen-fade coroutine that leaves a black full-screen image.
"""
import os
import shutil
import struct

ROOT = "/mnt/d/wendang/默认项目/ds-port"
SRC = os.path.join(ROOT, "work/apk_raw/lib/arm64-v8a/libil2cpp.so")
DST = os.path.join(ROOT, "build/app/App/DungeonSquad/arm64/lib/libil2cpp.so")

RET = b"\xc0\x03\x5f\xd6"
IAP = 0x2069670
SCENE = 0x2054508
LOAD_SCENE = 0x37D81E0

shutil.copyfile(SRC, DST)
with open(DST, "r+b") as f:
    f.seek(IAP)
    print("iap old", f.read(4).hex())
    f.seek(IAP)
    f.write(RET)

    imm = (LOAD_SCENE - SCENE) // 4
    assert -0x2000000 <= imm < 0x2000000, hex(imm)
    words = [
        0xA9BF7BFD,                    # stp x29, x30, [sp, #-16]!
        0x94000000 | (imm & 0x03FFFFFF),  # bl SceneManager.LoadSceneAsync(string)
        0xA8C17BFD,                    # ldp x29, x30, [sp], #16
        0xD65F03C0,                    # ret
    ]
    blob = b"".join(struct.pack("<I", w) for w in words)
    f.seek(SCENE)
    print("scene old", f.read(16).hex())
    f.seek(SCENE)
    f.write(blob)
    f.seek(SCENE)
    assert f.read(16) == blob
print("patched", DST)
