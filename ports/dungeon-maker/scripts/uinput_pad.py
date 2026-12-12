#!/usr/bin/env python3
"""Virtual Xbox pad for ua_host testing on the Miyoo Flip.

Creates a /dev/uinput gamepad (045e:028e, "Xbox Wireless Controller") and
executes commands from a FIFO so we can drive the ua_host pointer without
touching the real controls.

usage: uinput_pad.py /tmp/pad.fifo
commands (one per line):
  move <lx> <ly>        left stick, -1.0 .. 1.0
  rmove <rx> <ry>       right stick
  down a|b|x|y|start|select|l|r|up|down|left|right
  up   <same>
  tap  <same> [ms]
  sleep <ms>
  quit
"""
import os
import struct
import sys
import time
import fcntl

UINPUT = "/dev/uinput"
EV_SYN, EV_KEY, EV_ABS = 0, 1, 3
ABS_X, ABS_Y, ABS_RX, ABS_RY = 0, 1, 3, 4
BTN = {
    "a": 304, "b": 305, "x": 307, "y": 308,
    "l": 310, "r": 311, "select": 314, "start": 315,
    "up": 544, "down": 545, "left": 546, "right": 547,
}

def ioc(dir_, type_, nr, size):
    return (dir_ << 30) | (size << 16) | (ord(type_) << 8) | nr

def io(type_, nr):
    return ioc(0, type_, nr, 0)

def iow(type_, nr, size):
    return ioc(1, type_, nr, size)

UI_SET_EVBIT = iow('U', 100, 4)
UI_SET_KEYBIT = iow('U', 101, 4)
UI_SET_ABSBIT = iow('U', 103, 4)
UI_DEV_CREATE = io('U', 1)
UI_DEV_DESTROY = io('U', 2)

ABS_MAX = 32767

def emit(fd, typ, code, val):
    os.write(fd, struct.pack("<qqHHi", 0, 0, typ, code, val))

def main():
    fifo = sys.argv[1]
    fd = os.open(UINPUT, os.O_WRONLY | os.O_NONBLOCK)
    fcntl.ioctl(fd, UI_SET_EVBIT, EV_KEY)
    fcntl.ioctl(fd, UI_SET_EVBIT, EV_ABS)
    fcntl.ioctl(fd, UI_SET_EVBIT, EV_SYN)
    for code in BTN.values():
        fcntl.ioctl(fd, UI_SET_KEYBIT, code)
    for code in (ABS_X, ABS_Y, ABS_RX, ABS_RY):
        fcntl.ioctl(fd, UI_SET_ABSBIT, code)

    # struct uinput_user_dev
    name = b"Xbox Wireless Controller"
    dev = bytearray(1116)
    dev[0:len(name)] = name
    struct.pack_into("<HHH", dev, 80, 0x045e, 0x028e, 0x0110)
    for code in (ABS_X, ABS_Y, ABS_RX, ABS_RY):
        struct.pack_into("<i", dev, 92 + code * 4, ABS_MAX)
        struct.pack_into("<i", dev, 348 + code * 4, -ABS_MAX)
    os.write(fd, bytes(dev))
    fcntl.ioctl(fd, UI_DEV_CREATE)
    time.sleep(0.5)

    def stick(axis, v):
        emit(fd, EV_ABS, axis, int(max(-1.0, min(1.0, v)) * ABS_MAX))
        emit(fd, EV_SYN, 0, 0)

    try:
        if not os.path.exists(fifo):
            os.mkfifo(fifo)
        fifo_fd = os.open(fifo, os.O_RDWR)
        with os.fdopen(fifo_fd, "r") as f:
            for line in f:
                parts = line.split()
                if not parts:
                    continue
                cmd = parts[0]
                if cmd == "quit":
                    break
                if cmd == "move":
                    stick(ABS_X, float(parts[1]))
                    stick(ABS_Y, float(parts[2]))
                elif cmd == "rmove":
                    stick(ABS_RX, float(parts[1]))
                    stick(ABS_RY, float(parts[2]))
                elif cmd in ("down", "up"):
                    code = BTN[parts[1]]
                    emit(fd, EV_KEY, code, 1 if cmd == "down" else 0)
                    emit(fd, EV_SYN, 0, 0)
                elif cmd == "tap":
                    code = BTN[parts[1]]
                    ms = int(parts[2]) if len(parts) > 2 else 80
                    emit(fd, EV_KEY, code, 1)
                    emit(fd, EV_SYN, 0, 0)
                    time.sleep(ms / 1000.0)
                    emit(fd, EV_KEY, code, 0)
                    emit(fd, EV_SYN, 0, 0)
                elif cmd == "sleep":
                    time.sleep(int(parts[1]) / 1000.0)
    finally:
        fcntl.ioctl(fd, UI_DEV_DESTROY)
        os.close(fd)

if __name__ == "__main__":
    main()
