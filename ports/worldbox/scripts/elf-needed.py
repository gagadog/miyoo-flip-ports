#!/usr/bin/env python3
"""Print DT_NEEDED / SONAME / RPATH of an ELF64 file."""
import struct
import sys

path = sys.argv[1]
d = open(path, "rb").read()
assert d[:4] == b"\x7fELF"
assert d[4] == 2, "only ELF64"
endian = "<" if d[5] == 1 else ">"
e_phoff = struct.unpack_from(endian + "Q", d, 0x20)[0]
e_phentsize = struct.unpack_from(endian + "H", d, 0x36)[0]
e_phnum = struct.unpack_from(endian + "H", d, 0x38)[0]

segs = []
for i in range(e_phnum):
    off = e_phoff + i * e_phentsize
    p_type, p_flags, p_offset, p_vaddr, p_paddr, p_filesz, p_memsz, p_align = struct.unpack_from(
        endian + "IIQQQQQQ", d, off)
    segs.append((p_type, p_offset, p_vaddr, p_filesz))


def vaddr_to_off(va):
    for p_type, p_offset, p_vaddr, p_filesz in segs:
        if p_type == 1 and p_vaddr <= va < p_vaddr + p_filesz:
            return p_offset + (va - p_vaddr)
    return None


for i in range(e_phnum):
    off = e_phoff + i * e_phentsize
    p_type, p_flags, p_offset, p_vaddr, p_paddr, p_filesz, p_memsz, p_align = struct.unpack_from(
        endian + "IIQQQQQQ", d, off)
    if p_type != 2:  # PT_DYNAMIC
        continue
    strtab = None
    entries = []
    for j in range(p_filesz // 16):
        tag, val = struct.unpack_from(endian + "qQ", d, p_offset + j * 16)
        if tag == 0:
            break
        entries.append((tag, val))
        if tag == 5:
            strtab = val
    stroff = vaddr_to_off(strtab)
    names = {1: "NEEDED", 14: "SONAME", 15: "RPATH", 29: "RUNPATH"}
    print(path)
    print("  interpreter:", end=" ")
    for i2 in range(e_phnum):
        off2 = e_phoff + i2 * e_phentsize
        t2 = struct.unpack_from(endian + "I", d, off2)[0]
        if t2 == 3:
            po = struct.unpack_from(endian + "Q", d, off2 + 8)[0]
            end = d.find(b"\0", po)
            print(d[po:end].decode())
            break
    else:
        print("(none)")
    for tag, val in entries:
        if tag in names:
            o = stroff + val
            end = d.find(b"\0", o)
            print(f"  {names[tag]}: {d[o:end].decode()}")
