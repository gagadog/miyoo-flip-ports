#!/usr/bin/env python3
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
old = """g_keep = kr && *kr && *kr != '0' ? (!strcmp(kr, "draw") ? 2 : atoi(kr)) : 0;"""
new = """g_keep = kr && *kr && *kr != '0' ? (!strcmp(kr, "draw") ? 2 : (atoi(kr) > 0 ? atoi(kr) : 1)) : 0;"""
if old not in s:
    raise SystemExit("anchor missing")
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8").write(s)
print("ok")
