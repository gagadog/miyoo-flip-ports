#!/usr/bin/env python3
"""Rebuild the local App/WorldBox/arm64 tree for the working WorldBox port.

Layout:
    lib/*.so                 the game's own APK libraries (incl. FMOD)
    data/files/mono/...      Mono runtime from assets/Mono/mono.zip
    data/external/mono/*.dll game assemblies from assets/Mono/Managed.zip
    assets/Master*.bank      FMOD banks ua_host serves for file:///android_asset
    worldbox.apk             repacked with all assets stored
    ua_host64                patched host (FMOD init signature + JNI_OnLoad)
    android_package.json
"""
import os
import shutil

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
game = os.path.join(root, "game")
arm = os.path.join(root, "device-stock", "App", "WorldBox", "arm64")
work = os.path.join(root, "work")

# 1. wipe generated parts
for name in ("lib", "data", "assets", "cache", "external", "files", "m", "mon", "mono", "mono612", "fmodlib"):
    p = os.path.join(arm, name)
    if os.path.isdir(p):
        shutil.rmtree(p)

# 2. game libraries
libdir = os.path.join(arm, "lib")
os.makedirs(libdir)
for name in os.listdir(os.path.join(game, "lib", "arm64-v8a")):
    if name.endswith(".so"):
        shutil.copy2(os.path.join(game, "lib", "arm64-v8a", name), os.path.join(libdir, name))

# 3. mono tree (files/mono from mono.zip, external/mono from Managed.zip)
src = os.path.join(work, "mono-files", "mono")
if not os.path.isdir(src):
    raise SystemExit("run build-mono-files.py first")
shutil.copytree(src, os.path.join(arm, "data", "files", "mono"))
shutil.copytree(os.path.join(arm, "data", "files", "mono", "lib", "mono", "4.5"),
                os.path.join(arm, "data", "external", "mono"))

# 3b. patched game assembly: only the console patch
# (the game's own "30 FPS limit" option stays authoritative;
#  patch-fps60.py is an optional override, not used here)
patched = os.path.join(work, "Assembly-CSharp-noconsole.dll")
if os.path.isfile(patched):
    for p in (os.path.join(arm, "data", "external", "mono", "Assembly-CSharp.dll"),
              os.path.join(arm, "data", "files", "mono", "lib", "mono", "4.5", "Assembly-CSharp.dll")):
        shutil.copy2(patched, p)

# 4. FMOD banks: ua_host maps file:///android_asset/<name> to assets/<name>
assets = os.path.join(arm, "assets")
os.makedirs(assets)
for name in ("Master.bank", "Master.strings.bank"):
    p = os.path.join(game, "assets", name)
    if os.path.isfile(p):
        shutil.copy2(p, os.path.join(assets, name))

# 5. the patched host (FMOD JNI signature + JNI_OnLoad on preloaded libraries)
host = os.path.join(work, "ua_host64.patched")
if os.path.isfile(host):
    shutil.copy2(host, os.path.join(arm, "ua_host64"))

# 6. APK: the repacked one with every asset stored (ua_host needs it)
stored = os.path.join(work, "worldbox-stored.apk")
if os.path.isfile(stored):
    shutil.copy2(stored, os.path.join(arm, "worldbox.apk"))

total = 0
count = 0
for dirpath, _dirs, files in os.walk(arm):
    for f in files:
        count += 1
        total += os.path.getsize(os.path.join(dirpath, f))
print(f"rebuilt {arm}: {count} files, {total / 1024 / 1024:.1f} MB")
