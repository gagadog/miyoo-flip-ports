#!/usr/bin/env python3
"""Create a virtual key device and press Select+Start, so exitwatch.py can be tested without hands."""
import fcntl
import glob
import os
import struct
import time

EV_SYN, EV_KEY = 0, 1
BTN_SELECT, BTN_START = 314, 315
UI_SET_EVBIT = 0x40045564
UI_SET_KEYBIT = 0x40045565
UI_DEV_SETUP = 0x405C5503
UI_DEV_CREATE = 0x5501
UI_DEV_DESTROY = 0x5502
NAME = b"UA Test Pad"


def emit(fd, typ, code, val):
    os.write(fd, struct.pack("llHHi", 0, 0, typ, code, val))


def main():
    fd = os.open("/dev/uinput", os.O_WRONLY | os.O_NONBLOCK)
    fcntl.ioctl(fd, UI_SET_EVBIT, EV_KEY)
    for code in (BTN_SELECT, BTN_START):
        fcntl.ioctl(fd, UI_SET_KEYBIT, code)
    buf = struct.pack("HHHH", 3, 0x1234, 0x5678, 1) + NAME.ljust(80, b"\0") + struct.pack("I", 0)
    fcntl.ioctl(fd, UI_DEV_SETUP, buf)
    fcntl.ioctl(fd, UI_DEV_CREATE)
    time.sleep(1.0)

    node = ""
    for dev in sorted(glob.glob("/sys/class/input/event*")):
        try:
            with open(os.path.join(dev, "device", "name")) as f:
                if f.read().strip() == NAME.decode():
                    node = "/dev/input/" + os.path.basename(dev)
        except OSError:
            pass
    with open("/tmp/vpad", "w") as f:
        f.write(node + "\n")
    print("virtual pad:", node, flush=True)

    time.sleep(12)                      # let the watcher be started against it
    emit(fd, EV_KEY, BTN_SELECT, 1)
    emit(fd, EV_SYN, 0, 0)
    time.sleep(0.3)
    emit(fd, EV_KEY, BTN_START, 1)
    emit(fd, EV_SYN, 0, 0)
    time.sleep(0.3)
    emit(fd, EV_KEY, BTN_START, 0)
    emit(fd, EV_KEY, BTN_SELECT, 0)
    emit(fd, EV_SYN, 0, 0)
    time.sleep(1.0)
    fcntl.ioctl(fd, UI_DEV_DESTROY)
    os.close(fd)
    print("done", flush=True)


if __name__ == "__main__":
    main()
