import os, sys, glob
p = "/dev/input/event5"
print("exists", os.path.exists(p))
try:
    fd = os.open(p, os.O_RDONLY)
    print("opened", fd)
    os.close(fd)
except OSError as e:
    print("error", e.errno, e.strerror)
print("glob:", sorted(glob.glob("/sys/class/input/event*"))[:4])
for dev in sorted(glob.glob("/sys/class/input/event*")):
    try:
        with open(os.path.join(dev, "device", "name")) as f:
            n = f.read().strip()
        if n:
            print(dev, "->", n)
    except OSError as e:
        print(dev, "no name", e.errno)
