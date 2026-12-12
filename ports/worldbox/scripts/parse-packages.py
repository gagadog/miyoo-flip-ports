#!/usr/bin/env python3
"""Print package stanzas from a Debian Packages.gz for named packages."""
import gzip
import sys

path = sys.argv[1]
want = set(sys.argv[2:])
text = gzip.open(path, "rt", encoding="utf-8", errors="replace").read()
for stanza in text.split("\n\n"):
    d = {}
    for line in stanza.splitlines():
        if ": " in line:
            k, v = line.split(": ", 1)
            d[k] = v
    if d.get("Package") in want:
        print(d.get("Package"), d.get("Version"), d.get("Filename"))
