#!/usr/bin/env python3
import base64
import json
import os
import sys

root = "/mnt/d/wendang/默认项目/ds-port/work/apk_raw/assets/aa"
cat = os.path.join(root, "catalog.json")

with open(cat, "r", encoding="utf-8") as f:
    txt = f.read()
print("catalog bytes:", len(txt))
print("RuntimePath in text:", txt.count("RuntimePath"))
print("defaultlocalgroup in text:", txt.count("defaultlocalgroup"))

data = json.loads(txt)
print("keys:", list(data.keys()))

for key in ("m_BucketDataString", "m_EntryDataString", "m_ExtraDataString"):
    if key in data:
        raw = base64.b64decode(data[key])
        print(key, "->", len(raw), "bytes")

# dump printable strings from the decoded sections
for key in ("m_EntryDataString", "m_ExtraDataString", "m_BucketDataString"):
    if key not in data:
        continue
    raw = base64.b64decode(data[key])
    strings = []
    cur = bytearray()
    for b in raw:
        if 32 <= b < 127:
            cur.append(b)
        else:
            if len(cur) >= 6:
                strings.append(cur.decode())
            cur = bytearray()
    if len(cur) >= 6:
        strings.append(cur.decode())
    print("==", key, "strings:")
    for s in strings[:20]:
        print("  ", s)
