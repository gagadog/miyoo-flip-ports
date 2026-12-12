import os, sys, glob, struct, time, traceback
print("start", flush=True)
try:
    path = None
    for dev in sorted(glob.glob("/sys/class/input/event*")):
        try:
            with open(os.path.join(dev, "device", "name")) as f:
                n = f.read().strip()
        except OSError:
            continue
        print("cand", dev, n, flush=True)
        if n == "MIYOO Player1":
            path = "/dev/" + os.path.basename(dev)
    print("path", path, flush=True)
    fd = os.open(path, os.O_RDONLY)
    print("opened", fd, flush=True)
    t = time.time()
    while time.time() - t < 3:
        d = os.read(fd, 24)
        print("read", len(d), flush=True)
    os.close(fd)
except Exception:
    traceback.print_exc()
