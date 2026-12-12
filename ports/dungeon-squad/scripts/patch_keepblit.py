#!/usr/bin/env python3
"""UA_GL_KEEPFIX=blit: resolve the target's tiles with a 1x1 glBlitFramebuffer into a scratch FBO."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "g_fix == 6" in s:
    print("already patched"); raise SystemExit

old = """    if (g_fix == 4 || g_fix == 5) {         // copied framebuffer -> texture: a tile resolve"""
new = """    if (g_fix == 6) {                       // 1 pixel blitted to a scratch framebuffer: a tile resolve
        static GLuint fbo2, tex2;
        static void (*r_GenFbo)(GLsizei, GLuint *), (*r_BindFbo)(GLenum, GLuint), (*r_FbTex)(GLenum, GLenum, GLenum, GLuint, GLint);
        static void (*r_Blit)(GLint, GLint, GLint, GLint, GLint, GLint, GLint, GLint, GLbitfield, GLenum);
        static void (*r_GenTex2)(GLsizei, GLuint *);
        static void (*r_TexImg2)(GLenum, GLint, GLint, GLsizei, GLsizei, GLint, GLenum, GLenum, const void *);
        if (!r_GenFbo) {
            r_GenFbo = (void (*)(GLsizei, GLuint *))real("glGenFramebuffers");
            r_BindFbo = (void (*)(GLenum, GLuint))real("glBindFramebuffer");
            r_FbTex = (void (*)(GLenum, GLenum, GLenum, GLuint, GLint))real("glFramebufferTexture2D");
            r_Blit = (void (*)(GLint, GLint, GLint, GLint, GLint, GLint, GLint, GLint, GLbitfield, GLenum))real("glBlitFramebuffer");
            r_GenTex2 = (void (*)(GLsizei, GLuint *))real("glGenTextures");
            r_TexImg2 = (void (*)(GLenum, GLint, GLint, GLsizei, GLsizei, GLint, GLenum, GLenum, const void *))real("glTexImage2D");
            if (!r_BindTex) r_BindTex = (void (*)(GLenum, GLuint))real("glBindTexture");
        }
        if (r_GenFbo && r_BindFbo && r_FbTex && r_Blit && r_GenTex2 && r_TexImg2 && r_BindTex) {
            if (!fbo2) {
                r_GenTex2(1, &tex2);
                GLint prev_tex = 0;
                r_GetIntegerv(0x8069, &prev_tex);
                r_BindTex(0x0DE1, tex2);
                r_TexImg2(0x0DE1, 0, GL_RGBA, 1, 1, 0, GL_RGBA, GL_UNSIGNED_BYTE, NULL);
                r_BindTex(0x0DE1, (GLuint)prev_tex);
                r_GenFbo(1, &fbo2);
                r_BindFbo(0x8CA9 /* DRAW */, fbo2);
                r_FbTex(0x8CA9, GL_COLOR_ATTACHMENT0, 0x0DE1, tex2, 0);
            }
            if ((GLuint)rfb != fb) r_BindFramebuffer(GL_READ_FRAMEBUFFER, fb);
            r_BindFbo(0x8CA9, fbo2);
            r_Blit(0, 0, 1, 1, 0, 0, 1, 1, 0x4000, 0x2600);
            r_BindFbo(0x8CA9, g_cur_fb);
            if ((GLuint)rfb != fb) r_BindFramebuffer(GL_READ_FRAMEBUFFER, (GLuint)rfb);
            g_drain_us += keep_now() - t0;
            return;
        }
    }
    if (g_fix == 4 || g_fix == 5) {         // copied framebuffer -> texture: a tile resolve"""
assert old in s
s = s.replace(old, new, 1)

old = """                      : !strcmp(fx, "copy") ? 4 : !strcmp(fx, "copyfull") ? 5 : atoi(fx)) : 0;"""
new = """                      : !strcmp(fx, "copy") ? 4 : !strcmp(fx, "copyfull") ? 5 : !strcmp(fx, "blit") ? 6 : atoi(fx)) : 0;"""
assert old in s
s = s.replace(old, new, 1)

# r_BindTex is defined in the copy branch only; hoist a shared pointer
old = """static void keep_read(GLuint fb)
{"""
new = """static void (*r_BindTex)(GLenum, GLuint);
static void keep_read(GLuint fb)
{"""
assert old in s
s = s.replace(old, new, 1)
s = s.replace("static void (*r_GenTex)(GLsizei, GLuint *), (*r_BindTex)(GLenum, GLuint);",
              "static void (*r_GenTex)(GLsizei, GLuint *);", 1)
s = s.replace("            r_BindTex = (void (*)(GLenum, GLuint))real(\"glBindTexture\");",
              "            if (!r_BindTex) r_BindTex = (void (*)(GLenum, GLuint))real(\"glBindTexture\");", 1)

open(p, "w", encoding="utf-8").write(s)
print("ok")
