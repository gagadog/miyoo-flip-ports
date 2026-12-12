#!/usr/bin/env python3
"""Dump bytes at an ELF virtual address.

Usage: python dump-vaddr.py file.so 0xVADDR [length] [--qwords]
"""
import struct
import sys


def sections(data):
    is64 = data[4] == 2
    endian = "<" if data[5] == 1 else ">"
    if is64:
        shoff = struct.unpack_from(endian + "Q", data, 0x28)[0]
        shentsize = struct.unpack_from(endian + "H", data, 0x3A)[0]
        shnum = struct.unpack_from(endian + "H", data, 0x3C)[0]
        fmt = endian + "IIQQQQIIQQ"
    else:
        shoff = struct.unpack_from(endian + "I", data, 0x20)[0]
        shentsize = struct.unpack_from(endian + "H", data, 0x2E)[0]
        shnum = struct.unpack_from(endian + "H", data, 0x30)[0]
        fmt = endian + "IIIIIIIIII"
    return [struct.unpack_from(fmt, data, shoff + i * shentsize) for i in range(shnum)], is64


def main():
    path = sys.argv[1]
    vaddr = int(sys.argv[2], 16)
    length = int(sys.argv[3], 16) if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else 0x100
    qwords = "--qwords" in sys.argv
    data = open(path, "rb").read()
    secs, is64 = sections(data)
    off = None
    for s in secs:
        if s[4] <= vaddr < s[4] + s[5]:
            off = s[4] + (vaddr - s[3])
            break
    if off is None:
        raise SystemExit("vaddr not mapped")
    blob = data[off:off + length]
    if qwords:
        for i in range(0, len(blob) - 7, 8):
            print(f"{vaddr + i:#x}: {struct.unpack_from('<Q', blob, i)[0]:#018x}")
    else:
        for i in range(0, len(blob), 16):
            chunk = blob[i:i + 16]
            print(f"{vaddr + i:#x}: {chunk.hex(' '):<47s} {''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk)}")


if __name__ == "__main__":
    main()
