#!/usr/bin/env python3
"""Patch the Miyoo settings launcher to use /tmp/elona instead of
/mnt/SDCARD/App/Elona.

Only NUL-terminated C strings are rewritten, and every replacement keeps the
original byte length (padding with NULs) so no offsets or sizes inside the
binary change.
"""
import pathlib
import sys

OLD = b"/mnt/SDCARD/App/Elona"
NEW = b"/tmp/elona"


def patch(src: pathlib.Path, dst: pathlib.Path) -> int:
    data = bytearray(src.read_bytes())
    count = 0
    pos = 0
    while True:
        start = data.find(OLD, pos)
        if start < 0:
            break
        end = data.find(b"\0", start)
        if end < 0:
            raise SystemExit(f"unterminated string at {start:#x}")
        old = bytes(data[start:end])
        new = NEW + old[len(OLD):]
        if len(new) > len(old):
            raise SystemExit(f"replacement too long: {old!r} -> {new!r}")
        data[start:end] = new + b"\0" * (len(old) - len(new))
        count += 1
        pos = end

    if count == 0:
        raise SystemExit("no Miyoo paths found")
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(data)
    dst.chmod(0o755)
    return count


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: patch_launcher.py SRC DST")
    n = patch(pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]))
    print(f"patched {n} strings")
