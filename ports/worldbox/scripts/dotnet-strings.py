#!/usr/bin/env python3
"""Pull printable strings out of a .NET assembly (ASCII + UTF-16LE).

Usage:
    python dotnet-strings.py file.dll [regex ...]

With no regex, prints the first 200 unique strings.
"""
import re
import sys


def strings(path):
    data = open(path, "rb").read()
    out = []
    for m in re.finditer(rb"[\x20-\x7e]{4,}", data):
        out.append(m.group().decode("ascii", "replace"))
    for m in re.finditer(rb"(?:[\x20-\x7e]\x00){4,}", data):
        out.append(m.group().decode("utf-16le", "replace"))
    seen = set()
    for s in out:
        if s not in seen:
            seen.add(s)
            yield s


def main(argv):
    path = argv[1]
    pats = [re.compile(p, re.I) for p in argv[2:]]
    n = 0
    for s in strings(path):
        if pats and not any(p.search(s) for p in pats):
            continue
        print(s)
        n += 1
        if n >= 300:
            break


if __name__ == "__main__":
    main(sys.argv)
