#!/usr/bin/env python3
"""Minimal ELF reader: DT_NEEDED / SONAME / RPATH, and optionally dynamic symbols.

No third-party modules. Works on ELF32 and ELF64, little or big endian.
Usage:
    python elf-info.py file.so [file2.so ...]
    python elf-info.py --syms file.so
"""
import os
import struct
import sys

SHT_DYNAMIC = 6
SHT_DYNSYM = 11
DT_NULL = 0
DT_NEEDED = 1
DT_SONAME = 14
DT_RPATH = 15
DT_RUNPATH = 29


def _cstr(tab, off):
    end = tab.find(b"\0", off)
    if end < 0:
        end = len(tab)
    return tab[off:end].decode("utf-8", "replace")


def read_elf(path):
    with open(path, "rb") as fh:
        data = fh.read()
    if data[:4] != b"\x7fELF":
        raise ValueError("not an ELF file")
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

    sections = []
    for i in range(e_shnum):
        sections.append(struct.unpack_from(sh_fmt, data, e_shoff + i * e_shentsize))

    shstr = sections[e_shstrndx]
    shstr_data = data[shstr[4]:shstr[4] + shstr[5]]
    names = [_cstr(shstr_data, s[0]) for s in sections]

    def section_data(s):
        return data[s[4]:s[4] + s[5]]

    needed, soname, rpath, runpath = [], None, [], []
    for s in sections:
        if s[1] != SHT_DYNAMIC:
            continue
        tab = sections[s[6]]
        tabdata = section_data(tab)
        ent = s[9] or (16 if is64 else 8)
        for j in range(s[5] // ent):
            off = s[4] + j * ent
            if is64:
                tag, val = struct.unpack_from(endian + "qQ", data, off)
            else:
                tag, val = struct.unpack_from(endian + "iI", data, off)
            if tag == DT_NULL:
                break
            if tag == DT_NEEDED:
                needed.append(_cstr(tabdata, val))
            elif tag == DT_SONAME:
                soname = _cstr(tabdata, val)
            elif tag == DT_RPATH:
                rpath.append(_cstr(tabdata, val))
            elif tag == DT_RUNPATH:
                runpath.append(_cstr(tabdata, val))

    symbols = []
    for s in sections:
        if s[1] != SHT_DYNSYM:
            continue
        tab = sections[s[6]]
        tabdata = section_data(tab)
        ent = s[9] or (24 if is64 else 16)
        for j in range(s[5] // ent):
            off = s[4] + j * ent
            if is64:
                st_name, st_info, st_other, st_shndx = struct.unpack_from(endian + "IBBH", data, off)
                st_value, st_size = struct.unpack_from(endian + "QQ", data, off + 8)
            else:
                st_name, st_value, st_size, st_info, st_other, st_shndx = struct.unpack_from(
                    endian + "IIIBBH", data, off)
            symbols.append({
                "name": _cstr(tabdata, st_name),
                "value": st_value,
                "size": st_size,
                "bind": st_info >> 4,
                "type": st_info & 0xF,
                "shndx": st_shndx,
            })

    return names, needed, soname, rpath, runpath, symbols


def main(argv):
    show_syms = "--syms" in argv
    files = [a for a in argv[1:] if a != "--syms"]
    for path in files:
        try:
            names, needed, soname, rpath, runpath, symbols = read_elf(path)
        except Exception as exc:  # noqa: BLE001
            print("ERR", path, exc)
            continue
        print("=====", os.path.basename(path))
        print("  needed:", ", ".join(needed) if needed else "(none)")
        if soname:
            print("  soname:", soname)
        if rpath:
            print("  rpath:", ", ".join(rpath))
        if runpath:
            print("  runpath:", ", ".join(runpath))
        if show_syms:
            defined = [s["name"] for s in symbols if s["shndx"] != 0 and s["name"]]
            undefined = [s["name"] for s in symbols if s["shndx"] == 0 and s["name"]]
            print("  defined:", len(defined), " undefined:", len(undefined))
            for key in ("il2cpp_", "mono_", "JNI_", "UnityPlayer", "ANativeWindow_",
                        "AAsset", "AMedia", "AAudio", "ALooper", "egl", "gl", "vk"):
                hits = [n for n in defined + undefined if n.startswith(key)]
                if hits:
                    print(f"  [{key}] {len(hits)}: " + ", ".join(sorted(set(hits))[:40]))


if __name__ == "__main__":
    main(sys.argv)
