#!/usr/bin/env python3
"""Build the distribution zip for the Dungeon Maker Miyoo Flip port."""
import os
import shutil
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(ROOT, "build", "app")
OUT = os.path.join(ROOT, "dist", "地牢制造者DungeonMaker-1.11.32-Miyoo-Flip.zip")

VOLATILE = {
    "App/DungeonMaker/arm64/data",
    "App/DungeonMaker/arm64/files",
    "App/DungeonMaker/arm64/cache",
    "App/DungeonMaker/arm64/external",
    "App/DungeonMaker/home",
}
STORE_EXT = (".apk", ".so")


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    if os.path.exists(OUT):
        os.remove(OUT)
    n = 0
    total = 0
    with zipfile.ZipFile(OUT, "w", allowZip64=True) as z:
        # stable order, directories first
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
                full = os.path.join(dirpath, name)
                arel = (arc + name)
                if skip:
                    continue
                if name.endswith(".log") or name.endswith(".ppm"):
                    continue
                z.write(full, arel,
                        compress_type=zipfile.ZIP_STORED if name.lower().endswith(STORE_EXT)
                        else zipfile.ZIP_DEFLATED)
                n += 1
                total += os.path.getsize(full)
        # INSTALL.txt at the root
        inst = os.path.join(ROOT, "build", "INSTALL.txt")
        if os.path.exists(inst):
            z.write(inst, "INSTALL.txt", compress_type=zipfile.ZIP_DEFLATED)
    print("zip:", OUT)
    print("files:", n, "payload:", round(total / 1048576, 1), "MB",
          "zip size:", round(os.path.getsize(OUT) / 1048576, 1), "MB")

    # integrity + listing check
    with zipfile.ZipFile(OUT) as z:
        bad = z.testzip()
        if bad:
            print("BAD ENTRY:", bad)
            sys.exit(1)
        names = z.namelist()
        print("entries:", len(names))
        for key in ("App/DungeonMaker/launch.sh",
                    "App/DungeonMaker/arm64/ua_host64",
                    "App/DungeonMaker/arm64/game.apk",
                    "App/DungeonMaker/arm64/lib/libil2cpp.so",
                    "App/DungeonMaker/arm64/android_package.json",
                    "Roms/PM/DungeonMaker.sh"):
            print(("OK  " if key in names else "MISS"), key)


if __name__ == "__main__":
    main()
