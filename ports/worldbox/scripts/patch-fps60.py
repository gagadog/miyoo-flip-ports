#!/usr/bin/env python3
"""Force WorldBox's targetFrameRate to 60 (disable the fps_lock_30 option).

Patches `PlayerConfig.setVsync` and `OptionsLibrary.<initAppOptions>b__3_2`:
the `ldsfld fps_lock_30` before the branch becomes `ldc.i4.0` (so the branch
always takes the 60 path).

Usage: python patch-fps60.py in.dll out.dll
"""
import sys

import dnfile
from dncil.cil.body import reader as body_reader

src, dst = sys.argv[1], sys.argv[2]
pe = dnfile.dnPE(src)

owner = {}
for t in pe.net.mdtables.TypeDef.rows:
    ns = str(t.TypeNamespace or "")
    name = (ns + "." if ns else "") + str(t.TypeName)
    for m in (t.MethodList or []):
        owner[id(m.row)] = name

targets = []
for m in pe.net.mdtables.MethodDef.rows:
    o = owner.get(id(m))
    if m.Name == "setVsync" and o == "PlayerConfig":
        targets.append(m)
    elif m.Name == "<initAppOptions>b__3_2":
        targets.append(m)
if not targets:
    raise SystemExit("methods not found")

data = bytearray(open(src, "rb").read())
for m in targets:
    rva = m.Rva
    for s in pe.sections:
        if s.VirtualAddress <= rva < s.VirtualAddress + max(s.Misc_VirtualSize, s.SizeOfRawData):
            base = s.PointerToRawData + (rva - s.VirtualAddress)
            break
    else:
        raise SystemExit("section not found")
    body = body_reader.read_method_body_from_bytes(pe.get_data(rva))
    n = 0
    for ins in body.instructions:
        operand = ins.operand
        if hasattr(operand, "value"):
            operand = operand.value
        if ins.opcode.name == "ldsfld" and operand == 0x04001020:
            off = base + ins.offset
            if data[off:off + 5] != b"\x7e\x20\x10\x00\x04":
                raise SystemExit(f"unexpected bytes at {off:#x}: {data[off:off+5].hex()}")
            data[off:off + 5] = b"\x16\x00\x00\x00\x00"  # ldc.i4.0 + nops
            n += 1
    print(f"patched {owner.get(id(m))}::{m.Name}: {n} site(s)")

open(dst, "wb").write(data)
print("wrote", dst)
