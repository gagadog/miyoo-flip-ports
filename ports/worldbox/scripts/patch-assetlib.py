#!/usr/bin/env python3
"""Patch AssetManager.add so the asset libraries load regardless of Application.version.

The 2022.3 build gates BaseAssetLibrary loading on `Application.version[0] == '0'`.
Our host reports version "1.0", which leaves PlayerConfig.options_library empty and
makes PlayerConfig.initNewSave() throw KeyNotFoundException("language").

Patch: turn the early `ret` at IL_0011 into `nop`, so the version test is ignored
while the stack stays balanced (`beq.s` still pops its two operands).

Usage: python patch-assetlib.py in.dll out.dll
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
    if m.Name == "add" and owner.get(id(m)) == "AssetManager":
        target = m
        break
if target is None:
    raise SystemExit("AssetManager::add not found")

rva = target.Rva
for s in pe.sections:
    if s.VirtualAddress <= rva < s.VirtualAddress + max(s.Misc_VirtualSize, s.SizeOfRawData):
        off = s.PointerToRawData + (rva - s.VirtualAddress)
        break
else:
    raise SystemExit("section not found")

data = bytearray(open(src, "rb").read())
if data[off] & 0x3 != 2:
    raise SystemExit(f"not a tiny method body: {data[off]:#x}")
if data[off + 0x0f] != 0x2E or data[off + 0x10] != 0x01:
    raise SystemExit(f"unexpected branch bytes at {off + 0x0f:#x}: "
                     f"{data[off + 0x0f]:#x} {data[off + 0x10]:#x}")
if data[off + 0x11] != 0x2A:
    raise SystemExit(f"unexpected ret byte at {off + 0x11:#x}: {data[off + 0x11]:#x}")
data[off + 0x11] = 0x00  # ret -> nop
open(dst, "wb").write(data)
print(f"patched {dst}: file offset {off + 0x11:#x} 2a -> 00 (AssetManager::add early ret)")
