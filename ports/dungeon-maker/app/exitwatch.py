#!/usr/bin/env python3
"""Start+Select hard-exit fallback for the Miyoo Flip ports.

Reads the real pad directly (/dev/input/eventN, "MIYOO Player1"), so it works
even when Unity/the host is stuck. Normal exits should still use the game's own
menu; this is the emergency way out.
"""
import glob
import os
import signal
import struct
import time

PAD_NAME = "MIYOO Player1"
BTN_SELECT = 314
BTN_START = 315
HOST_PREFIX = "ua_host"


def find_pad():
    """The event node of the built-in pad, by name (the number can move)."""
    forced = os.environ.get("PAD_EVENT")
    if forced:
        return forced
    for dev in sorted(glob.glob("/sys/class/input/event*")):
        try:
            with open(os.path.join(dev, "device", "name"), "r") as f:
                name = f.read().strip()
        except OSError:
            continue
        if name == PAD_NAME:
            return "/dev/input/" + os.path.basename(dev)
    return "/dev/input/event5"


def host_pids():
    pids = []
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            with open("/proc/%s/comm" % d, "r") as f:
                if f.read().strip().startswith(HOST_PREFIX):
                    pids.append(int(d))
        except OSError:
            pass
    return pids


def kill_host():
    for pid in host_pids():
        try:
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass


def main():
    while True:
        path = find_pad()
        try:
            fd = os.open(path, os.O_RDONLY)
        except OSError:
            time.sleep(1.0)          # pad not there yet
            continue
        pressed = set()
        start = time.time()
        try:
            while True:
                data = os.read(fd, 24)
                if len(data) < 24:
                    continue
                _sec, _usec, typ, code, val = struct.unpack("<qqHHI", data)
                if typ != 1:
                    continue
                if time.time() - start < 1.5:   # ignore what the pad held at launch
                    continue
                if val:
                    pressed.add(code)
                else:
                    pressed.discard(code)
                if BTN_START in pressed and BTN_SELECT in pressed:
                    time.sleep(0.7)
                    kill_host()
                    pressed.clear()
        except OSError:
            time.sleep(0.5)          # device re-opened (pad re-enumerated)
        finally:
            try:
                os.close(fd)
            except OSError:
                pass


if __name__ == "__main__":
    main()
