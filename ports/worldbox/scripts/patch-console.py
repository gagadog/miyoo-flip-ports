#!/usr/bin/env python3
"""Make LogHandler.openConsole() a no-op so errors do not pop the console window.

The in-game console (toggled by Y / grave) still works; only the automatic
"show console on error" is disabled.

Usage: python patch-console.py in.dll out.dll
"""
import sys

import dnfile

src, dst = sys.argv[1], sys.argv[2]
pe = dnfile.dnPE(src)

owner = {}
for t in pe.net.mdtables.TypeDef.rows:
    ns = str(t.TypeNamespace or "")
    name = (ns + "." if ns else "") + str(t.TypeName)
    for m in (t.MethodList or []):
        owner[id(m.row)] = name

target = None
for m in pe.net.mdtables.MethodDef.rows:
    if m.Name == "openConsole" and owner.get(id(m)) == "LogHandler":
        target = m
        break
if target is None:
    raise SystemExit("LogHandler::openConsole not found")

rva = target.Rva
for s in pe.sections:
    if s.VirtualAddress <= rva < s.VirtualAddress + max(s.Misc_VirtualSize, s.SizeOfRawData):
        off = s.PointerToRawData + (rva - s.VirtualAddress)
        break
else:
    raise SystemExit("section not found")

data = bytearray(open(src, "rb").read())
header = data[off]
hword = data[off] | (data[off + 1] << 8)
if header & 0x3 == 0x2:
    code = off + 1
elif header & 0x3 == 0x3:
    code = off + ((hword >> 12) & 0xF) * 4
else:
    raise SystemExit(f"unknown method header {header:#x}")
if data[code] != 0x7E:  # ldsfld
    raise SystemExit(f"unexpected first opcode {data[code]:#x} at {code:#x}")
# ret + nops over the 5-byte ldsfld
data[code:code + 5] = b"\x2a\x00\x00\x00\x00"
open(dst, "wb").write(data)
print(f"patched {dst}: LogHandler::openConsole at {code:#x} -> ret")
