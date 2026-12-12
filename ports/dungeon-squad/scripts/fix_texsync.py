#!/usr/bin/env python3
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
old = "static int g_texsync;\nstatic void tex_sync(void)"
new = "static void *real(const char *name);\nstatic int g_texsync;\nstatic void tex_sync(void)"
if old in s and "static void *real(const char *name);\nstatic int g_texsync;" not in s:
    s = s.replace(old, new, 1)
    open(p, "w", encoding="utf-8").write(s)
    print("ok")
else:
    print("nothing to do")
