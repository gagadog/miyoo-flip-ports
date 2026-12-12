#!/usr/bin/env python3
"""UA_GL_KEEPFIX selects what forces a draw to materialise:
   read (default) = glReadPixels 1px, pbo = the same into a pixel-pack buffer (no CPU stall),
   flush = glFlush, finish = glFinish."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()

if "UA_GL_KEEPFIX" in s:
    print("already patched")
    raise SystemExit

old = """static int g_keep, g_noinval;"""
new = """static int g_keep, g_noinval, g_fix;   // UA_GL_KEEPREAD, UA_GL_NOINVAL, UA_GL_KEEPFIX
static void (*r_Flush2)(void);
static void (*r_Finish2)(void);"""
assert old in s
s = s.replace(old, new, 1)

old = """    unsigned char px[4] = { 0, 0, 0, 0 };
    r_ReadPixels(vp[0] + vp[2] / 2, vp[1] + vp[3] / 2, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, px);
    r_ReadPixels(vp[0] + vp[2] / 4, vp[1] + vp[3] / 4, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, px);
    drain_errors();"""
new = """    if (g_fix == 2) { if (r_Flush2) r_Flush2(); if ((GLuint)rfb != fb) r_BindFramebuffer(GL_READ_FRAMEBUFFER, (GLuint)rfb); return; }
    if (g_fix == 3) { if (r_Finish2) r_Finish2(); if ((GLuint)rfb != fb) r_BindFramebuffer(GL_READ_FRAMEBUFFER, (GLuint)rfb); return; }
    unsigned char px[4] = { 0, 0, 0, 0 };
    if (g_fix == 1) {
        static GLuint pbo_id;
        static void (*r_GenBuffers)(GLsizei, GLuint *);
        static void (*r_BufferData)(GLenum, long, const void *, GLenum);
        if (!r_GenBuffers) { r_GenBuffers = real("glGenBuffers"); r_BufferData = real("glBufferData"); }
        if (r_GenBuffers && r_BufferData) {
            if (!pbo_id) {
                r_GenBuffers(1, &pbo_id);
                r_BindBuffer(GL_PIXEL_PACK_BUFFER, pbo_id);
                r_BufferData(GL_PIXEL_PACK_BUFFER, 16, NULL, 0x88E8 /* STREAM_READ */);
            } else r_BindBuffer(GL_PIXEL_PACK_BUFFER, pbo_id);
            r_ReadPixels(vp[0] + vp[2] / 2, vp[1] + vp[3] / 2, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, NULL);
            r_ReadPixels(vp[0] + vp[2] / 4, vp[1] + vp[3] / 4, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, NULL);
            r_BindBuffer(GL_PIXEL_PACK_BUFFER, 0);
            if (pbo && r_BindBuffer) r_BindBuffer(GL_PIXEL_PACK_BUFFER, (GLuint)pbo);
            drain_errors();
            if ((GLuint)rfb != fb) r_BindFramebuffer(GL_READ_FRAMEBUFFER, (GLuint)rfb);
            return;
        }
    }
    r_ReadPixels(vp[0] + vp[2] / 2, vp[1] + vp[3] / 2, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, px);
    r_ReadPixels(vp[0] + vp[2] / 4, vp[1] + vp[3] / 4, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, px);
    drain_errors();"""
assert old in s
s = s.replace(old, new, 1)

# our helper uses real() and a 3-arg r_BufferData: declare real() early and use its own pointer type
old = """static void keep_read(GLuint fb)
{"""
new = """static void *real(const char *name);
static void keep_read(GLuint fb)
{"""
assert old in s
s = s.replace(old, new, 1)
s = s.replace("static void (*r_BufferData)(GLenum, long, const void *, GLenum);",
              "static void (*r_BufferData)(GLenum, long long, const void *, GLenum);", 1)

# parse the new knob
old = """    const char *ni = getenv("UA_GL_NOINVAL");"""
new = """    const char *fx = getenv("UA_GL_KEEPFIX");
    g_fix = fx && *fx ? (!strcmp(fx, "pbo") ? 1 : !strcmp(fx, "flush") ? 2 : !strcmp(fx, "finish") ? 3 : atoi(fx)) : 0;
    if (g_keep && g_fix) { r_Flush2 = real("glFlush"); r_Finish2 = real("glFinish"); }
    const char *ni = getenv("UA_GL_NOINVAL");"""
assert old in s
s = s.replace(old, new, 1)

old = """            fprintf(stderr, "[gl] keepread %d noinval %d (%d entry points)\\n", g_keep, g_noinval, k);"""
new = """            fprintf(stderr, "[gl] keepread %d fix %d noinval %d (%d entry points)\\n", g_keep, g_fix, g_noinval, k);"""
assert old in s
s = s.replace(old, new, 1)

open(p, "w", encoding="utf-8").write(s)
print("ok")
