#!/usr/bin/env python3
"""UA_GL_FORCE_READ: do the drain through keep_read (viewport centre, bindings restored) instead of a
bare glReadPixels(0,0)."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "UA_GL_FORCE_READ\") && *getenv" not in s:
    print("force-read block missing"); raise SystemExit
old = """    if (getenv("UA_GL_FORCE_READ") && *getenv("UA_GL_FORCE_READ") != '0') {
        static void *(*rp)(int, int, int, int, unsigned, unsigned, void *);
        if (!rp) rp = (void *(*)(int, int, int, int, unsigned, unsigned, void *))real("glReadPixels");
        if (rp) {
            unsigned char px[4];
            rp(0, 0, 1, 1, 0x1908, 0x1401, px);
        }
    }"""
new = """    if (getenv("UA_GL_FORCE_READ") && *getenv("UA_GL_FORCE_READ") != '0') keep_read(g_cur_fb);"""
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8").write(s)
print("ok")
