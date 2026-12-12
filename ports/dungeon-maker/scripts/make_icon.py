#!/usr/bin/env python3
import sys
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGBA")
im = im.resize((80, 80), Image.LANCZOS)
im.save(dst)
print(dst, im.size)
