#!/usr/bin/env python3
"""Hard-exit fallback for the Dungeon Village 2 port: Start+Select on the Miyoo pad.

Reads /dev/input/event5 (MIYOO Player1) directly. Normal exits should use the
game's own menu; this is only for when the game is stuck.
"""
import os
import signal
import struct

EVENT = "/dev/input/event5"
BTN_START = 315
BTN_SELECT = 314


def host_pid():
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            with open(f"/proc/{d}/comm", "r") as f:
                if f.read().strip() == "ua_host64":
                    return int(d)
        except OSError:
            pass
    return None


def kill_host():
    pid = host_pid()
    if pid:
        try:
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass


def main():
    fd = os.open(EVENT, os.O_RDONLY)
    pressed = set()
    try:
        while True:
            data = os.read(fd, 24)
            if len(data) < 24:
                continue
            _sec, _usec, typ, code, val = struct.unpack("<qqHHI", data)
            if typ != 1:  # EV_KEY
                continue
            if val:
                pressed.add(code)
            else:
                pressed.discard(code)
            if BTN_START in pressed and BTN_SELECT in pressed:
                kill_host()
                return
    finally:
        os.close(fd)


if __name__ == "__main__":
    main()
