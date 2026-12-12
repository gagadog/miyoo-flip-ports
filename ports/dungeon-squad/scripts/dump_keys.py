#!/usr/bin/env python3
import base64
import json

p = "/mnt/d/wendang/默认项目/ds-port/work/apk_raw/assets/aa/catalog.json"
d = json.load(open(p, encoding="utf-8"))
for key in ("m_KeyDataString", "m_BucketDataString", "m_EntryDataString", "m_ExtraDataString"):
    raw = base64.b64decode(d[key])
    print("==", key, len(raw))
    out = []
    cur = bytearray()
    for b in raw:
        if 32 <= b < 127:
            cur.append(b)
        else:
            if len(cur) >= 4:
                out.append(cur.decode())
            cur = bytearray()
    if len(cur) >= 4:
        out.append(cur.decode())
    print(out[:60])
