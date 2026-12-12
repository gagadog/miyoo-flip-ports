#!/usr/bin/env python3
import sys
from PIL import Image
for src in sys.argv[1:]:
    im = Image.open(src).convert("RGB")
    dst = src.rsplit(".", 1)[0] + ".png"
    im.save(dst)
    print(dst, im.size)
