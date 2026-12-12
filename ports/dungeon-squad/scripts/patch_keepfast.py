#!/usr/bin/env python3
"""UA_GL_KEEPFAST=1: the drain without the glGetError sweep and the viewport query."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "g_keepfast" in s:
    print("already patched"); raise SystemExit

old = """static int g_keep, g_noinval, g_fix;   // UA_GL_KEEPREAD, UA_GL_NOINVAL, UA_GL_KEEPFIX"""
new = """static int g_keep, g_noinval, g_fix;   // UA_GL_KEEPREAD, UA_GL_NOINVAL, UA_GL_KEEPFIX
static int g_keepfast;                 // UA_GL_KEEPFAST"""
assert old in s
s = s.replace(old, new, 1)

old = """    GLint vp[4] = { 0, 0, 1, 1 };
    r_GetIntegerv(GL_VIEWPORT, vp);"""
new = """    GLint vp[4] = { 0, 0, 1, 1 };
    if (g_keepfast) { vp[2] = 1; } else r_GetIntegerv(GL_VIEWPORT, vp);"""
assert old in s
s = s.replace(old, new, 1)

old = """    drain_errors();
    if (pbo && r_BindBuffer) r_BindBuffer(GL_PIXEL_PACK_BUFFER, (GLuint)pbo);
    if ((GLuint)rfb != fb) r_BindFramebuffer(GL_READ_FRAMEBUFFER, (GLuint)rfb);
    g_drain_us += keep_now() - t0;"""
new = """    if (!g_keepfast) drain_errors();
    if (pbo && r_BindBuffer) r_BindBuffer(GL_PIXEL_PACK_BUFFER, (GLuint)pbo);
    if ((GLuint)rfb != fb) r_BindFramebuffer(GL_READ_FRAMEBUFFER, (GLuint)rfb);
    g_drain_us += keep_now() - t0;"""
assert old in s
s = s.replace(old, new, 1)

old = """    { const char *rr = getenv("UA_GL_RTREDIRECT");"""
new = """    { const char *kf = getenv("UA_GL_KEEPFAST"); g_keepfast = kf && *kf && *kf != '0'; }
    { const char *rr = getenv("UA_GL_RTREDIRECT");"""
assert old in s
s = s.replace(old, new, 1)

open(p, "w", encoding="utf-8").write(s)
print("ok")
