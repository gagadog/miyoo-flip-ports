#!/usr/bin/env python3
"""Compare defined symbol sets from two elf-syms.py dumps."""
import sys

def syms(path):
    out = set()
    for line in open(path, encoding="utf-8", errors="replace"):
        parts = line.split("\t")
        if len(parts) >= 2 and parts[1] == "def":
            out.add(parts[0])
    return out


a = syms(sys.argv[1])
b = syms(sys.argv[2])
print(f"{sys.argv[1]}: {len(a)} defined")
print(f"{sys.argv[2]}: {len(b)} defined")
print(f"only in A ({len(a - b)}):")
for s in sorted(a - b):
    print("  ", s)
print(f"only in B ({len(b - a)}):")
for s in sorted(b - a):
    print("  ", s)
