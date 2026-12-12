#!/usr/bin/env python3
"""Find code references to a virtual address in an AArch64 ELF.

Handles adrp + add/ldr/str immediate pairs (also with ldr pre/post-index).

Usage: python find-ref.py file.so 0xVADDR [0xVADDR2 ...]
"""
import struct
import sys

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from capstone.arm64 import ARM64_OP_REG, ARM64_OP_IMM, ARM64_OP_MEM


def sections(data):
    is64 = data[4] == 2
    endian = "<" if data[5] == 1 else ">"
    assert is64
    shoff = struct.unpack_from(endian + "Q", data, 0x28)[0]
    shentsize = struct.unpack_from(endian + "H", data, 0x3A)[0]
    shnum = struct.unpack_from(endian + "H", data, 0x3C)[0]
    fmt = endian + "IIQQQQIIQQ"
    return [struct.unpack_from(fmt, data, shoff + i * shentsize) for i in range(shnum)]


def main():
    path = sys.argv[1]
    targets = {int(t, 16) for t in sys.argv[2:]}
    data = open(path, "rb").read()
    secs = sections(data)
    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    md.detail = True
    for s in secs:
        # SHT_PROGBITS=1, executable flag SHF_EXECINSTR=4
        if s[1] != 1 or not (s[2] & 4):
            continue
        blob = data[s[4]:s[4] + s[5]]
        insns = list(md.disasm(blob, s[3]))
        for i, ins in enumerate(insns):
            if ins.id == 0:
                continue
            # track adrp value per register
            pass
        # two-pass: maintain adrp reg values
        adrp = {}
        for i, ins in enumerate(insns):
            m = ins.mnemonic
            ops = ins.operands
            if m == "adrp" and len(ops) == 2 and ops[0].type == ARM64_OP_REG and ops[1].type == ARM64_OP_IMM:
                adrp[ins.reg_name(ops[0].reg)] = ops[1].imm
                continue
            if m in ("add", "ldr", "str", "ldrb", "strb", "ldur", "stur", "ldrsw", "ldrsb", "ldrh", "strh") and len(ops) >= 2:
                base = None
                off = 0
                if ops[0].type == ARM64_OP_MEM:
                    base = ins.reg_name(ops[0].mem.base)
                    off = ops[0].mem.disp
                elif len(ops) >= 3 and ops[1].type == ARM64_OP_MEM:
                    base = ins.reg_name(ops[1].mem.base)
                    off = ops[1].mem.disp
                if base in adrp:
                    va = adrp[base] + off
                    if va in targets:
                        lo = max(0, i - 3)
                        print(f"--- ref to {va:#x} at {ins.address:#x} ---")
                        for j in range(lo, min(len(insns), i + 2)):
                            print(f"  {insns[j].address:#x}: {insns[j].mnemonic}\t{insns[j].op_str}")
                continue
            # invalidate adrp of written register
            if ops and ops[0].type == ARM64_OP_REG:
                adrp.pop(ins.reg_name(ops[0].reg), None)


if __name__ == "__main__":
    main()
