#!/usr/bin/env python3
"""Dump the string pool of a binary AndroidManifest.xml (AXML).

Usage:
    python axml-strings.py AndroidManifest.xml [regex ...]
"""
import re
import struct
import sys


def dump(path):
    data = open(path, "rb").read()
    if struct.unpack_from("<H", data, 0)[0] != 0x0003:
        raise SystemExit("not an AXML file")
    pos = 8
    while pos + 8 <= len(data):
        ctype, hsize, csize = struct.unpack_from("<HHI", data, pos)
        if csize == 0:
            break
        if ctype == 0x0001:  # RES_STRING_POOL_TYPE
            count, style_count, flags, strings_start, styles_start = struct.unpack_from(
                "<IIIII", data, pos + 8)
            utf8 = bool(flags & 0x100)
            offsets = struct.unpack_from("<%dI" % count, data, pos + hsize)
            base = pos + strings_start
            out = []
            for off in offsets:
                p = base + off
                if utf8:
                    ln = data[p]
                    p += 1
                    if ln & 0x80:
                        ln = ((ln & 0x7F) << 8) | data[p]
                        p += 1
                    out.append(data[p:p + ln].decode("utf-8", "replace"))
                else:
                    ln = struct.unpack_from("<H", data, p)[0]
                    p += 2
                    if ln & 0x8000:
                        ln = ((ln & 0x7FFF) << 16) | struct.unpack_from("<H", data, p)[0]
                        p += 2
                    out.append(data[p:p + ln * 2].decode("utf-16le", "replace"))
            return out
        pos += csize
    return []


def main(argv):
    path = argv[1]
    pats = [re.compile(p, re.I) for p in argv[2:]]
    for s in dump(path):
        if not s:
            continue
        if pats and not any(p.search(s) for p in pats):
            continue
        print(s)


if __name__ == "__main__":
    main(sys.argv)
