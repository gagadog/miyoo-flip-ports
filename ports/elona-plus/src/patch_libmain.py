#!/usr/bin/env python3
"""Patch libmain.so so it does not leave the process in ./assets.

The upstream Android/Linux build calls chdir("./assets") in elona::dirinfo()
but does not restore the original directory.  On KMSDRM this is compensated by
absolute paths; on the Wayland compatibility build it makes the game look for
./assets/graphic/... from inside ./assets and exit.  NOPing that single chdir
keeps the working directory at the game root, which is what the asset loader
expects.

Usage: patch_libmain.py SRC DST
"""
from __future__ import annotations

import pathlib
import struct
import sys

from elftools.elf.elffile import ELFFile

CHDIR_VADDR = 0x2B17C10
OLD = 0x940632D0  # bl chdir@plt
# Simulate a successful chdir (w0 = 0) without changing directory.
PATCH = 0x52800000  # mov w0, #0


def vaddr_to_offset(elf: ELFFile, va: int) -> int:
    for seg in elf.iter_segments():
        if seg["p_type"] != "PT_LOAD":
            continue
        start = seg["p_vaddr"]
        end = start + seg["p_filesz"]
        if start <= va < end:
            return seg["p_offset"] + (va - start)
    raise SystemExit(f"vaddr {va:#x} not in a PT_LOAD segment")


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("usage: patch_libmain.py SRC DST")
    src = pathlib.Path(sys.argv[1])
    dst = pathlib.Path(sys.argv[2])

    with src.open("rb") as f:
        elf = ELFFile(f)
        off = vaddr_to_offset(elf, CHDIR_VADDR)

    data = bytearray(src.read_bytes())
    cur = struct.unpack_from("<I", data, off)[0]
    if cur != OLD:
        raise SystemExit(
            f"unexpected instruction at {off:#x}: {cur:#010x} (expected {OLD:#010x})"
        )
    struct.pack_into("<I", data, off, PATCH)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(data)
    dst.chmod(0o755)
    print(f"patched libmain chdir at file offset {off:#x} -> {dst}")


if __name__ == "__main__":
    main()
