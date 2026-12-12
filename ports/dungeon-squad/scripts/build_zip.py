#!/usr/bin/env python3
"""Build the Dungeon Squad distribution zip."""
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(ROOT, "build", "app")
OUT = os.path.join(ROOT, "dist", "地牢小队-1.08.12-Miyoo-Flip.zip")

VOLATILE = {
    "App/DungeonSquad/arm64/data",
    "App/DungeonSquad/arm64/files",
    "App/DungeonSquad/arm64/cache",
    "App/DungeonSquad/arm64/external",
    "App/DungeonSquad/home",
}
STORE_EXT = (".apk", ".so")


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    if os.path.exists(OUT):
        os.remove(OUT)
    n = 0
    total = 0
    with zipfile.ZipFile(OUT, "w", allowZip64=True) as z:
        for dirpath, dirnames, filenames in os.walk(APP):
            dirnames.sort()
            rel = os.path.relpath(dirpath, APP).replace("\\", "/")
            if rel == ".":
                continue
            arc = rel + "/"
            zi = zipfile.ZipInfo(arc)
            zi.external_attr = (0o40755 << 16) | 0x10
            z.writestr(zi, b"")
            skip = rel in VOLATILE
            for name in sorted(filenames):
                if skip:
                    continue
                if name.endswith((".log", ".ppm")):
                    continue
                full = os.path.join(dirpath, name)
                z.write(full, arc + name,
                        compress_type=zipfile.ZIP_STORED
                        if name.lower().endswith(STORE_EXT) else zipfile.ZIP_DEFLATED)
                n += 1
                total += os.path.getsize(full)
        inst = os.path.join(ROOT, "build", "INSTALL.txt")
        if os.path.exists(inst):
            z.write(inst, "INSTALL.txt", compress_type=zipfile.ZIP_DEFLATED)
    print("zip:", OUT)
    print("files:", n, "payload:", round(total / 1048576, 1), "MB",
          "zip:", round(os.path.getsize(OUT) / 1048576, 1), "MB")
    with zipfile.ZipFile(OUT) as z:
        bad = z.testzip()
        if bad:
            print("BAD", bad)
            sys.exit(1)
        names = z.namelist()
        for key in ("App/DungeonSquad/launch.sh",
                    "App/DungeonSquad/arm64/ua_host64",
                    "App/DungeonSquad/arm64/game.apk",
                    "App/DungeonSquad/arm64/lib/libil2cpp.so",
                    "App/DungeonSquad/arm64/assets/aa/Android/"
                    "defaultlocalgroup_assets_all_ff7175fcd5900886c39222138206abe6.bundle",
                    "Roms/PM/地牢小队.sh"):
            print(("OK  " if key in names else "MISS"), key)


if __name__ == "__main__":
    main()
