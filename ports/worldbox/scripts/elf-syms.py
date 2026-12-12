#!/usr/bin/env python3
"""Dump dynamic symbols from an ELF: name, defined/undef, bind, type, value, size."""
import struct
import sys


def read_elf(path):
    data = open(path, "rb").read()
    if data[:4] != b"\x7fELF":
        raise SystemExit("not ELF")
    is64 = data[4] == 2
    endian = "<" if data[5] == 1 else ">"
    if is64:
        e_shoff = struct.unpack_from(endian + "Q", data, 0x28)[0]
        e_shentsize = struct.unpack_from(endian + "H", data, 0x3A)[0]
        e_shnum = struct.unpack_from(endian + "H", data, 0x3C)[0]
        e_shstrndx = struct.unpack_from(endian + "H", data, 0x3E)[0]
        sh_fmt = endian + "IIQQQQIIQQ"
    else:
        e_shoff = struct.unpack_from(endian + "I", data, 0x20)[0]
        e_shentsize = struct.unpack_from(endian + "H", data, 0x2E)[0]
        e_shnum = struct.unpack_from(endian + "H", data, 0x30)[0]
        e_shstrndx = struct.unpack_from(endian + "H", data, 0x32)[0]
        sh_fmt = endian + "IIIIIIIIII"
    secs = [struct.unpack_from(sh_fmt, data, e_shoff + i * e_shentsize) for i in range(e_shnum)]
    return data, is64, endian, secs


def cstr(tab, off):
    end = tab.find(b"\0", off)
    return tab[off:end].decode("utf-8", "replace")


def main(path):
    data, is64, endian, secs = read_elf(path)
    for s in secs:
        # SHT_DYNSYM = 11, SHT_SYMTAB = 2
        if s[1] not in (2, 11):
            continue
        tab = secs[s[6]]
        strdata = data[tab[4]:tab[4] + tab[5]]
        ent = s[9] or (24 if is64 else 16)
        for j in range(s[5] // ent):
            off = s[4] + j * ent
            if is64:
                st_name, st_info, st_other, st_shndx = struct.unpack_from(endian + "IBBH", data, off)
                st_value, st_size = struct.unpack_from(endian + "QQ", data, off + 8)
            else:
                st_name, st_value, st_size, st_info, st_other, st_shndx = struct.unpack_from(
                    endian + "IIIBBH", data, off)
            name = cstr(strdata, st_name)
            if not name:
                continue
            print(f"{name}\t{'undef' if st_shndx == 0 else 'def'}\t{st_info >> 4}\t{st_info & 0xF}\t0x{st_value:x}\t{st_size}")


if __name__ == "__main__":
    main(sys.argv[1])
