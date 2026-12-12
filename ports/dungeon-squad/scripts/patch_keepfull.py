#!/usr/bin/env python3
"""UA_GL_KEEPREAD=full: at each change of draw target (and before the swap) read the whole surface
back into a pixel-pack buffer, so every tile of it is resolved into the texture."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "g_keep == 4" in s:
    print("already patched"); raise SystemExit

old = """    if (g_fix == 2) { if (r_Flush2) r_Flush2(); if ((GLuint)rfb != fb) r_BindFramebuffer(GL_READ_FRAMEBUFFER, (GLuint)rfb); return; }"""
new = """    if (g_keep == 4) {                       // the whole surface, into a buffer: every tile resolved
        static GLuint pbo_id;
        static void (*r_GenBuffers)(GLsizei, GLuint *);
        static void (*r_BufferData)(GLenum, long long, const void *, GLenum);
        if (!r_GenBuffers) { r_GenBuffers = real("glGenBuffers"); r_BufferData = real("glBufferData"); }
        if (r_GenBuffers && r_BufferData && r_BindBuffer) {
            if (!pbo_id) r_GenBuffers(1, &pbo_id);
            r_BindBuffer(GL_PIXEL_PACK_BUFFER, pbo_id);
            r_BufferData(GL_PIXEL_PACK_BUFFER, (long long)vp[2] * vp[3] * 4, NULL, 0x88E8 /* STREAM_READ */);
            r_ReadPixels(0, 0, vp[2], vp[3], GL_RGBA, GL_UNSIGNED_BYTE, NULL);
            r_BindBuffer(GL_PIXEL_PACK_BUFFER, (GLuint)pbo);
            drain_errors();
            if ((GLuint)rfb != fb) r_BindFramebuffer(GL_READ_FRAMEBUFFER, (GLuint)rfb);
        }
        g_drain_us += keep_now() - t0;
        return;
    }
    if (g_fix == 2) { if (r_Flush2) r_Flush2(); if ((GLuint)rfb != fb) r_BindFramebuffer(GL_READ_FRAMEBUFFER, (GLuint)rfb); return; }"""
assert old in s
s = s.replace(old, new, 1)

# the viewport is needed in full mode
old = """    if (g_keepfast) { vp[2] = 1; } else r_GetIntegerv(GL_VIEWPORT, vp);"""
new = """    if (g_keepfast && g_keep != 4) { vp[2] = 1; } else r_GetIntegerv(GL_VIEWPORT, vp);"""
assert old in s
s = s.replace(old, new, 1)

# trigger at target changes and before the swap, like pass mode
old = """        if (g_keep == 1 && fb != g_cur_fb) keep_read(g_cur_fb);"""
new = """        if ((g_keep == 1 || g_keep == 4) && fb != g_cur_fb) keep_read(g_cur_fb);"""
assert old in s
s = s.replace(old, new, 1)

old = """    if (g_keep == 3 && g_draws_since_drain) { g_draws_since_drain = 0; keep_read(g_cur_fb); }"""
new = """    if (g_keep == 3 && g_draws_since_drain) { g_draws_since_drain = 0; keep_read(g_cur_fb); }
    if (g_keep == 4) keep_read(g_cur_fb);"""
assert old in s
s = s.replace(old, new, 1)

# parse "full"
old = """    g_keep = kr && *kr && *kr != '0' ? (!strcmp(kr, "draw") ? 2 : !strcmp(kr, "buf") ? 3 : (atoi(kr) > 0 ? atoi(kr) : 1)) : 0;"""
new = """    g_keep = kr && *kr && *kr != '0' ? (!strcmp(kr, "draw") ? 2 : !strcmp(kr, "buf") ? 3 : !strcmp(kr, "full") ? 4
             : (atoi(kr) > 0 ? atoi(kr) : 1)) : 0;"""
assert old in s
s = s.replace(old, new, 1)

open(p, "w", encoding="utf-8").write(s)
print("ok")
