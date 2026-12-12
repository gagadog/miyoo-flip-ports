#!/usr/bin/env python3
import re

p = "/mnt/d/wendang/默认项目/ds-port/work/apk_raw/assets/bin/Data/Managed/Metadata/global-metadata.dat"
data = open(p, "rb").read()
for pat in (b"OutGame", b"0_Scenes", b"Loading", b"Battle"):
    print("==", pat)
    seen = set()
    for m in re.finditer(re.escape(pat), data):
        s = data[max(0, m.start() - 20):m.start() + 40]
        # extract printable run
        run = re.findall(rb"[\x20-\x7e]{4,}", s)
        for r in run:
            t = r.decode("ascii", "ignore")
            if t not in seen:
                seen.add(t)
                print("  ", t)
        if len(seen) > 12:
            break
