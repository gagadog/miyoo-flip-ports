#!/usr/bin/env python3
"""Log how many drains a frame does (every 60 frames) so the per-drain cost is known."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "drains/frame" in s:
    print("already patched"); raise SystemExit
old = """    if (getenv("UA_GL_FORCE_READ") && *getenv("UA_GL_FORCE_READ") != '0') keep_read(g_cur_fb);"""
new = """    if (getenv("UA_GL_FORCE_READ") && *getenv("UA_GL_FORCE_READ") != '0') keep_read(g_cur_fb);
    if (g_keep) {
        static long frames, drains, acc;
        acc += g_drain_n;
        g_drain_n = 0;
        if (++frames % 60 == 0) {
            fprintf(stderr, "[keep] %.1f drains/frame\\n", (double)acc / 60.0);
            acc = 0;
        }
    }"""
assert old in s
s = s.replace(old, new, 1)
old = """static void keep_read(GLuint fb)
{"""
new = """static long g_drain_n;
static void keep_read(GLuint fb)
{
    g_drain_n++;"""
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8").write(s)
print("ok")
