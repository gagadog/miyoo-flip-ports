#!/usr/bin/env python3
"""Print printable strings from a binary, optionally filtered.

Usage: python strings-bin.py file [substring ...]
"""
import re
import sys

path = sys.argv[1]
filters = sys.argv[2:]
data = open(path, "rb").read()
for m in re.finditer(rb"[ -~]{4,}", data):
    s = m.group().decode("ascii", "replace")
    if not filters or any(f.lower() in s.lower() for f in filters):
        print(f"{m.start():#x}: {s}")
