#!/usr/bin/env python3
import base64
import json

p = "/mnt/d/wendang/默认项目/ds-port/work/apk_raw/assets/aa/catalog.json"
d = json.load(open(p, encoding="utf-8"))
raw = base64.b64decode(d["m_ExtraDataString"])
for off in (0, 60, 120, 140, 160, 180, 200, 220):
    print(off, raw[off:off + 48].hex(), repr(raw[off:off + 32]))
for pat in (b'{\x00"', b'{', b'm\x00_\x00'):
    print("pattern", pat, "at", raw.find(pat))
