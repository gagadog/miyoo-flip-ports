#!/usr/bin/env python3
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "UA_GL_FORCE_READ" in s:
    print("already patched")
    raise SystemExit
# forward declaration of real()
s = s.replace("void gltrace_frame(void)\n{", "static void *real(const char *name);\n\nvoid gltrace_frame(void)\n{", 1)
old = "    if (g_every <= 0) return;\n    g_frame++;"
new = """    if (getenv("UA_GL_FORCE_READ") && *getenv("UA_GL_FORCE_READ") != '0') {
        static void *(*rp)(int, int, int, int, unsigned, unsigned, void *);
        if (!rp) rp = (void *(*)(int, int, int, int, unsigned, unsigned, void *))real("glReadPixels");
        if (rp) {
            unsigned char px[4];
            rp(0, 0, 1, 1, 0x1908, 0x1401, px);
        }
    }
    if (g_every <= 0) return;
    g_frame++;"""
if old not in s:
    raise SystemExit("anchor not found")
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8").write(s)
print("patched gltrace.c")
