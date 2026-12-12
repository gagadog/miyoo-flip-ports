#!/usr/bin/env python3
"""Repack the WorldBox APK with all assets stored (uncompressed).

The ua_host64 AAssetManager in this build could not open the deflated
assets/Mono/mono.zip; storing the assets makes AAsset_getBuffer/read work.

Keeps: AndroidManifest.xml, resources.arsc, assets/**
Drops: lib/**, classes*.dex, res/**, META-INF/** (the host loads libs from
the separate lib/ folder and never runs the APK's Java side).
"""
import sys
import zipfile


def main(src, dst):
    keep_top = {"AndroidManifest.xml", "resources.arsc"}
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(
            dst, "w", compression=zipfile.ZIP_STORED, allowZip64=True) as zout:
        n = 0
        for info in zin.infolist():
            name = info.filename
            if name.endswith("/"):
                continue
            if not (name in keep_top or name.startswith("assets/")):
                continue
            data = zin.read(info)
            zout.writestr(name, data, compress_type=zipfile.ZIP_STORED)
            n += 1
            if n % 1000 == 0:
                print("  ", n, name, flush=True)
        print("entries:", n, flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
