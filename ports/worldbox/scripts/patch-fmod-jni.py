#!/usr/bin/env python3
"""Patch ua_host's org.fmod.FMOD.init JNI signature for Android builds.

FMOD for Unity's Android code calls `org.fmod.FMOD.init(activity)` with the
activity as a generic Object, so Unity looks up `init(Ljava/lang/Object;)V`.
The host registers `init(Landroid/content/Context;)V`, which never matches, so
the context is never stored. Rewrite that one register string in place.
"""
import sys

path = sys.argv[1]
data = bytearray(open(path, "rb").read())
old = b"(Landroid/content/Context;)V\x00"
new = b"(Ljava/lang/Object;)V\x00"
i = data.find(old)
if i == -1:
    raise SystemExit("signature not found (already patched?)")
if data.find(old, i + 1) != -1:
    raise SystemExit("more than one occurrence: patch manually")
data[i:i + len(old)] = new + b"\x00" * (len(old) - len(new))
open(path, "wb").write(data)
print(f"patched {path} at 0x{i:x}: {old!r} -> {new!r}")
