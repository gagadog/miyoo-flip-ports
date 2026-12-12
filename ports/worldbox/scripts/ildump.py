#!/usr/bin/env python3
"""Dump IL of a managed method from a .NET assembly.

Usage: python ildump.py assembly.dll TypeName MethodName [--all]
       python ildump.py assembly.dll MethodName
"""
import sys

import dnfile
from dncil.cil.body import reader as body_reader


def typename(pe, row):
    ns = row.TypeNamespace or ""
    return f"{ns}.{row.TypeName}" if ns else row.TypeName


def resolve_token(pe, token):
    table = token >> 24
    index = token & 0xFFFFFF
    try:
        if table == 0x70:
            s = pe.net.user_strings.get(index)
            return f'"{s}"'
        if table == 0x06:
            r = pe.net.mdtables.MethodDef.rows[index - 1]
            return f"MethodDef:{r.Name}"
        if table == 0x04:
            r = pe.net.mdtables.Field.rows[index - 1]
            return f"Field:{r.Name}"
        if table == 0x0A:
            r = pe.net.mdtables.MemberRef.rows[index - 1]
            return f"MemberRef:{r.Name}"
        if table == 0x01:
            r = pe.net.mdtables.TypeRef.rows[index - 1]
            return f"TypeRef:{typename(pe, r)}"
        if table == 0x02:
            r = pe.net.mdtables.TypeDef.rows[index - 1]
            return f"TypeDef:{typename(pe, r)}"
        if table == 0x1B:
            return "TypeSpec"
        if table == 0x11:
            return "StandAloneSig"
        return f"token:0x{token:08x}"
    except Exception as exc:  # noqa: BLE001
        return f"token:0x{token:08x}({exc})"


def main():
    path = sys.argv[1]
    args = [a for a in sys.argv[2:] if not a.startswith("--")]
    pe = dnfile.dnPE(path)

    types = {}
    owner = {}
    for t in pe.net.mdtables.TypeDef.rows:
        for m in (t.MethodList or []):
            owner[id(m.row)] = typename(pe, t)

    want_type = args[0] if len(args) > 1 else None
    methods = args[-1]

    for ridx, m in enumerate(pe.net.mdtables.MethodDef.rows, start=1):
        name = m.Name
        if name != methods:
            continue
        owners = [owner[id(m)]] if id(m) in owner else []
        if want_type and not any(o.endswith(want_type) for o in owners):
            continue
        print(f"=== {','.join(owners)}::{name}  rva=0x{m.Rva:x} ===")
        if not m.Rva:
            continue
        raw = pe.get_data(m.Rva)
        try:
            body = body_reader.read_method_body_from_bytes(raw)
        except Exception as exc:  # noqa: BLE001
            print("  (cannot parse body:", exc, ")")
            continue
        for ins in body.instructions:
            operand = ins.operand
            if hasattr(operand, "value"):
                operand = operand.value
            if isinstance(operand, int) and (operand >> 24) in (0x70, 0x06, 0x04, 0x0A, 0x01, 0x02, 0x1B, 0x11):
                operand = f"{operand:08x} ({resolve_token(pe, operand)})"
            print(f"  IL_{ins.offset:04x}: {str(ins.opcode):<12} {operand}")


if __name__ == "__main__":
    main()
