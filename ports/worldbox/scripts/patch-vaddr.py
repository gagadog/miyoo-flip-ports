#!/usr/bin/env python3
"""Patch a 32-bit word at an ELF virtual address.

Usage: python patch-vaddr.py in.so 0xVADDR 0xWORD [out.so]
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
    return [struct.unpack_from(fmt, data, shoff + i * shentsize) for i in range(shnum)], is64, endian


def vaddr_to_off(secs, vaddr):
    for s in secs:
        if s[4] <= vaddr < s[4] + s[5]:
            return s[4] + (vaddr - s[3])
    return None


def main():
    src, vaddr_s, word_s = sys.argv[1], sys.argv[2], sys.argv[3]
    dst = sys.argv[4] if len(sys.argv) > 4 else src
    data = bytearray(open(src, "rb").read())
    secs, is64, endian = sections(data)
    vaddr = int(vaddr_s, 16)
    word = int(word_s, 16)
    off = vaddr_to_off(secs, vaddr)
    if off is None:
        raise SystemExit("vaddr not mapped")
    print(f"vaddr 0x{vaddr:x} -> file offset 0x{off:x}; old {data[off:off+4].hex()}")
    data[off:off + 4] = struct.pack(endian + "I", word)
    with open(dst, "wb") as f:
        f.write(data)
    print(f"patched {dst}: {data[off:off+4].hex()}")


if __name__ == "__main__":
    main()
