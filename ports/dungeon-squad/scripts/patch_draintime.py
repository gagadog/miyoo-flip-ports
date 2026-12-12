#!/usr/bin/env python3
"""Log how long the drains take (µs per drain, and per frame)."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "drain us" in s:
    print("already patched"); raise SystemExit
old = """static long g_drain_n;
static void keep_read(GLuint fb)
{
    g_drain_n++;"""
new = """static long g_drain_n;
static double g_drain_us;
static double keep_now(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec * 1e6 + ts.tv_nsec / 1e3;
}
static void keep_read(GLuint fb)
{
    g_drain_n++;
    double t0 = keep_now();"""
assert old in s
s = s.replace(old, new, 1)

old = """    if ((GLuint)rfb != fb) r_BindFramebuffer(GL_READ_FRAMEBUFFER, (GLuint)rfb);
}"""
new = """    if ((GLuint)rfb != fb) r_BindFramebuffer(GL_READ_FRAMEBUFFER, (GLuint)rfb);
    g_drain_us += keep_now() - t0;
}"""
assert old in s
s = s.replace(old, new, 1)

old = """        if (++frames % 60 == 0) {
            fprintf(stderr, "[keep] %.1f drains/frame\\n", (double)acc / 60.0);
            acc = 0;
        }"""
new = """        if (++frames % 60 == 0) {
            fprintf(stderr, "[keep] %.1f drains/frame, %.0f us per drain, %.1f ms per frame\\n",
                    (double)acc / 60.0, acc ? g_drain_us / (double)acc : 0.0, g_drain_us / 60.0 / 1000.0);
            acc = 0;
            g_drain_us = 0;
        }"""
assert old in s
s = s.replace(old, new, 1)

# needs time.h
if "#include <time.h>" not in s:
    s = s.replace("#include <string.h>", "#include <string.h>\n#include <time.h>", 1)

open(p, "w", encoding="utf-8").write(s)
print("ok")
