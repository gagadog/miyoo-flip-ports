#!/usr/bin/env python3
"""Extract Debian .deb data.tar.* without dpkg/ar tools (Windows-safe)."""
import io
import os
import shutil
import sys
import tarfile


def ar_members(data):
    if data[:8] != b"!<arch>\n":
        raise SystemExit("not an ar archive")
    pos = 8
    while pos + 60 <= len(data):
        hdr = data[pos:pos + 60]
        name = hdr[0:16].decode("ascii", "replace").strip()
        size_s = hdr[48:58].decode("ascii", "replace").strip()
        try:
            size = int(size_s)
        except ValueError:
            break
        pos += 60
        body = data[pos:pos + size]
        yield name.rstrip("/"), body
        pos += size
        if size % 2:
            pos += 1


def main():
    for deb in sys.argv[1:]:
        data = open(deb, "rb").read()
        base = os.path.splitext(os.path.basename(deb))[0]
        dest = os.path.join(os.path.dirname(deb), "..", "mono612-extracted", base)
        os.makedirs(dest, exist_ok=True)
        for name, body in ar_members(data):
            if not name.startswith("data.tar"):
                continue
            print("extract", name, len(body), "->", dest, flush=True)
            links = []
            with tarfile.open(fileobj=io.BytesIO(body), mode="r:*") as tf:
                for m in tf:
                    if m.issym() or m.islnk():
                        links.append((m.name, m.linkname, m.issym()))
                        continue
                    if not m.isfile():
                        continue
                    src = tf.extractfile(m)
                    if src is None:
                        continue
                    out = os.path.join(dest, m.name.replace("/", os.sep))
                    os.makedirs(os.path.dirname(out), exist_ok=True)
                    with open(out, "wb") as fh:
                        shutil.copyfileobj(src, fh)
            if links:
                print("symlinks:", len(links))
                for n, t, s in links:
                    if "libmono" in n or "libmonosgen" in n:
                        print("  ", n, "->", t, "sym" if s else "hard")


if __name__ == "__main__":
    main()

