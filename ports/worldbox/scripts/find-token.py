#!/usr/bin/env python3
"""Find IL references to a metadata token across an assembly.

Usage: python find-token.py assembly.dll 0x040000E6 [0x...]
"""
import sys

import dnfile
from dncil.cil.body import reader as body_reader


def typename(pe, row):
    ns = row.TypeNamespace or ""
    return f"{ns}.{row.TypeName}" if ns else row.TypeName


def main():
    path = sys.argv[1]
    targets = {int(t, 16) for t in sys.argv[2:]}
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
        for ins in body.instructions:
            operand = ins.operand
            if hasattr(operand, "value"):
                operand = operand.value
            if isinstance(operand, int) and operand in targets:
                print(f"{owner.get(id(m), '?')}::{m.Name} IL_{ins.offset:04x}: {ins.opcode} 0x{operand:08x}")


if __name__ == "__main__":
    main()
