#!/usr/bin/env python3
import json
p = "/mnt/d/wendang/默认项目/ds-port/work/apk_raw/assets/aa/catalog.json"
d = json.load(open(p, encoding="utf-8"))
print("InternalIds:")
for i, s in enumerate(d.get("m_InternalIds", [])):
    print(i, repr(s))
print("Prefixes:")
for i, s in enumerate(d.get("m_InternalIdPrefixes", [])):
    print(i, repr(s))
print("Providers:", d.get("m_ProviderIds"))
print("ResourceProviders:", json.dumps(d.get("m_ResourceProviderData"))[:500])
