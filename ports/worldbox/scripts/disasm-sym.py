#!/usr/bin/env python3
"""Disassemble one symbol from an ELF64 file with capstone.

Usage: python disasm-sym.py file.so SYMBOL [max_insns]
"""
import struct
import sys

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM


def load(path):
    data = open(path, "rb").read()
    is64 = data[4] == 2
    endian = "<" if data[5] == 1 else ">"
    e_shoff = struct.unpack_from(endian + "Q", data, 0x28)[0]
    e_shentsize = struct.unpack_from(endian + "H", data, 0x3A)[0]
    e_shnum = struct.unpack_from(endian + "H", data, 0x3C)[0]
    e_shstrndx = struct.unpack_from(endian + "H", data, 0x3E)[0]
    sh_fmt = endian + "IIQQQQIIQQ"
    secs = [struct.unpack_from(sh_fmt, data, e_shoff + i * e_shentsize) for i in range(e_shnum)]
    shstr = secs[e_shstrndx]
    shstr_data = data[shstr[4]:shstr[4] + shstr[5]]
    names = []
    for s in secs:
        off = s[0]
        end = shstr_data.find(b"\0", off)
        names.append(shstr_data[off:end].decode("utf-8", "replace"))
    return data, secs, names


def find_sym(data, secs, names, symname):
    for s, name in zip(secs, names):
        if name not in (".symtab", ".dynsym"):
            continue
        strtab = secs[s[6]]
        strdata = data[strtab[4]:strtab[4] + strtab[5]]
        ent = s[9] or 24
        for j in range(s[5] // ent):
            off = s[4] + j * ent
            st_name, st_info, st_other, st_shndx = struct.unpack_from("<IBBH", data, off)
            st_value, st_size = struct.unpack_from("<QQ", data, off + 8)
            end = strdata.find(b"\0", st_name)
            nm = strdata[st_name:end].decode("utf-8", "replace")
            if nm == symname:
                return st_value, st_size, st_shndx
    return None


def vaddr_to_off(secs, vaddr):
    for s in secs:
        if s[4] <= vaddr < s[4] + s[5]:
            return s[4] + (vaddr - s[3])
    return None


def read_cstr(data, off):
    end = data.find(b"\0", off)
    return data[off:end].decode("utf-8", "replace")


def main():
    path, sym = sys.argv[1], sys.argv[2]
    max_ins = int(sys.argv[3]) if len(sys.argv) > 3 else 120
    data, secs, names = load(path)
    if sym.startswith("0x"):
        addr = int(sym, 16)
        size = 256
        shndx = -1
        hit = (addr, size, shndx)
    else:
        hit = find_sym(data, secs, names, sym)
        if not hit:
            print("symbol not found:", sym)
            return
    addr, size, shndx = hit
    print(f"symbol {sym}: addr=0x{addr:x} size=0x{size:x} shndx={shndx}")
    off = vaddr_to_off(secs, addr)
    if off is None:
        print("no file offset")
        return
    code = data[off:off + max(size, 256)]
    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    md.detail = True
    last_adrp = {}
    for ins in md.disasm(code, addr):
        extra = ""
        # resolve adrp/add string references (best effort)
        if ins.mnemonic == "adrp" and ins.operands:
            try:
                reg = ins.reg_name(ins.operands[0].reg)
                imm = ins.operands[1].imm
                # capstone prints the absolute page for adrp
                last_adrp[reg] = imm
            except Exception:
                pass
        elif ins.mnemonic == "add" and len(ins.operands) >= 3:
            try:
                dst = ins.reg_name(ins.operands[0].reg)
                src = ins.reg_name(ins.operands[1].reg)
                imm = ins.operands[2].imm
                if src in last_adrp:
                    target = last_adrp[src] + imm
                    toff = vaddr_to_off(secs, target)
                    if toff is not None:
                        s = read_cstr(data, toff)
                        if s and all(32 <= ord(c) < 127 for c in s[:40]):
                            extra = f'   ; "{s}"'
            except Exception:
                pass
        print(f"0x{ins.address:x}: {ins.mnemonic:<8} {ins.op_str}{extra}")
        max_ins -= 1
        if max_ins <= 0:
            break


if __name__ == "__main__":
    main()
