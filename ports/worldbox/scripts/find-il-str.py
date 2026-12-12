#!/usr/bin/env python3
"""Find methods that reference a user string.

Usage: python find-il-str.py assembly.dll substring
"""
import sys

import dnfile
from dncil.cil.body import reader as body_reader


def typename(pe, row):
    ns = str(row.TypeNamespace or "")
    return (ns + "." if ns else "") + str(row.TypeName)


def main():
    path, needle = sys.argv[1], sys.argv[2]
    pe = dnfile.dnPE(path)
    owner = {}
    for t in pe.net.mdtables.TypeDef.rows:
        for m in (t.MethodList or []):
            owner[id(m.row)] = typename(pe, t)

    for m in pe.net.mdtables.MethodDef.rows:
        if not m.Rva:
            continue
        try:
            body = body_reader.read_method_body_from_bytes(pe.get_data(m.Rva))
        except Exception:  # noqa: BLE001
            continue
        hits = []
        for ins in body.instructions:
            operand = ins.operand
            if hasattr(operand, "value"):
                operand = operand.value
            if isinstance(operand, int) and (operand >> 24) == 0x70:
                try:
                    s = pe.net.user_strings.get(operand & 0xFFFFFF)
                except Exception:  # noqa: BLE001
                    continue
                if s and needle.lower() in str(s).lower():
                    hits.append(str(s))
        if hits:
            print(f"{owner.get(id(m), '?')}::{m.Name}  rva=0x{m.Rva:x}  {hits[:3]}")


if __name__ == "__main__":
    main()
