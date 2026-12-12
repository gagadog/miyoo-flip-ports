#!/usr/bin/env python3
"""UA_GL_KEEPFIX=copy: force the target's tile buffer into memory with glCopyTexSubImage2D (1 pixel)
instead of glReadPixels (no CPU transfer)."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "g_fix == 4" in s:
    print("already patched"); raise SystemExit

old = """    if (g_fix == 2) { if (r_Flush2) r_Flush2();"""
new = """    if (g_fix == 4) {                       // 1 pixel copied framebuffer -> texture: a tile resolve
        static GLuint tex;
        static void (*r_GenTex)(GLsizei, GLuint *), (*r_BindTex)(GLenum, GLuint);
        static void (*r_TexImg)(GLenum, GLint, GLint, GLsizei, GLsizei, GLint, GLenum, GLenum, const void *);
        static void (*r_CopySub)(GLenum, GLint, GLint, GLint, GLint, GLint, GLsizei, GLsizei);
        if (!r_GenTex) {
            r_GenTex = (void (*)(GLsizei, GLuint *))real("glGenTextures");
            r_BindTex = (void (*)(GLenum, GLuint))real("glBindTexture");
            r_TexImg = (void (*)(GLenum, GLint, GLint, GLsizei, GLsizei, GLint, GLenum, GLenum, const void *))real("glTexImage2D");
            r_CopySub = (void (*)(GLenum, GLint, GLint, GLint, GLint, GLint, GLsizei, GLsizei))real("glCopyTexSubImage2D");
        }
        if (r_GenTex && r_BindTex && r_TexImg && r_CopySub) {
            GLint prev_tex = 0;
            r_GetIntegerv(0x8069 /* GL_TEXTURE_BINDING_2D */, &prev_tex);
            if (!tex) {
                r_GenTex(1, &tex);
                r_BindTex(0x0DE1, tex);
                r_TexImg(0x0DE1, 0, GL_RGBA, 1, 1, 0, GL_RGBA, GL_UNSIGNED_BYTE, NULL);
            } else r_BindTex(0x0DE1, tex);
            r_CopySub(0x0DE1, 0, 0, 0, vp[0] + vp[2] / 2, vp[1] + vp[3] / 2, 1, 1);
            r_BindTex(0x0DE1, (GLuint)prev_tex);
            if ((GLuint)rfb != fb) r_BindFramebuffer(GL_READ_FRAMEBUFFER, (GLuint)rfb);
            g_drain_us += keep_now() - t0;
            return;
        }
    }
    if (g_fix == 2) { if (r_Flush2) r_Flush2();"""
assert old in s
s = s.replace(old, new, 1)

old = """    g_fix = fx && *fx ? (!strcmp(fx, "pbo") ? 1 : !strcmp(fx, "flush") ? 2 : !strcmp(fx, "finish") ? 3 : atoi(fx)) : 0;"""
new = """    g_fix = fx && *fx ? (!strcmp(fx, "pbo") ? 1 : !strcmp(fx, "flush") ? 2 : !strcmp(fx, "finish") ? 3
                      : !strcmp(fx, "copy") ? 4 : atoi(fx)) : 0;"""
assert old in s
s = s.replace(old, new, 1)

open(p, "w", encoding="utf-8").write(s)
print("ok")
