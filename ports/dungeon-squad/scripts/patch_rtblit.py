#!/usr/bin/env python3
"""UA_GL_RTBLIT=1: when the game's render texture is unbound for the window, copy it there with
glBlitFramebuffer (the driver's own path) and leave the game's full-screen blit draw out."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "UA_GL_RTBLIT" in s:
    print("already patched"); raise SystemExit

old = """static int g_rtredir;                   // UA_GL_RTREDIRECT"""
new = """static int g_rtredir;                   // UA_GL_RTREDIRECT
static int g_rtblit;                    // UA_GL_RTBLIT
static void (*r_BlitFb)(GLint, GLint, GLint, GLint, GLint, GLint, GLint, GLint, GLbitfield, GLenum);
static void (*r_BindFb3)(GLenum, GLuint);
static void rt_blit_to_window(void);"""
assert old in s
s = s.replace(old, new, 1)

# the copy: the target's colour texture -> the window's back buffer
old = """static int skip_blit(GLsizei count)"""
new = """static void rt_blit_to_window(void)
{
    if (!g_rtblit || !g_rt || !r_BlitFb || !r_BindFb3 || !r_GetIntegerv) return;
    GLint vp[4] = { 0, 0, 1, 1 };
    r_GetIntegerv(GL_VIEWPORT, vp);           // the target's size, before the window is bound
    if (vp[2] <= 0 || vp[3] <= 0) return;
    r_BindFb3(GL_READ_FRAMEBUFFER, g_rt);
    r_BindFb3(GL_DRAW_FRAMEBUFFER, 0);
    r_BlitFb(0, 0, vp[2], vp[3], 0, 0, vp[2], vp[3], 0x4000 /* COLOR_BUFFER_BIT */, 0x2600 /* NEAREST */);
    r_BindFb3(GL_READ_FRAMEBUFFER, 0);
    g_skipped++;
}

static int skip_blit(GLsizei count)"""
assert old in s
s = s.replace(old, new, 1)

# do it when the render texture is left for the window
old = """        if (g_rtredir && fb != 0) {"""
new = """        if (g_rtblit && g_rt && g_cur_fb == g_rt && fb == 0) rt_blit_to_window();
        if (g_rtredir && fb != 0) {"""
assert old in s
s = s.replace(old, new, 1)

# the blit needs the target known even without RTREDIRECT: pick it the same way
old = """    if (g_rtredir && !g_rt && g_cur_fb) {"""
new = """    if ((g_rtredir || g_rtblit) && !g_rt && g_cur_fb) {"""
assert old in s
s = s.replace(old, new, 1)

old = """        if (g_rtredir && !g_rt && g_cur_fb) {
            int i;"""
new = """        if ((g_rtredir || g_rtblit) && !g_rt && g_cur_fb) {
            int i;"""
assert old in s
s = s.replace(old, new, 1)

old = """    if (g_rtredir && !g_rt) {
        static long rf;
        if (++rf == 90) choose_rt();
    }"""
new = """    if ((g_rtredir || g_rtblit) && !g_rt) {
        static long rf;
        if (++rf == 90) choose_rt();
    }"""
assert old in s
s = s.replace(old, new, 1)

old = """    { const char *rr = getenv("UA_GL_RTREDIRECT"); g_rtredir = rr && *rr && *rr != '0'; }"""
new = """    { const char *rr = getenv("UA_GL_RTREDIRECT"); g_rtredir = rr && *rr && *rr != '0'; }
    { const char *rb = getenv("UA_GL_RTBLIT"); g_rtblit = rb && *rb && *rb != '0';
      if (g_rtblit) { r_BlitFb = real("glBlitFramebuffer"); r_BindFb3 = real("glBindFramebuffer"); } }"""
assert old in s
s = s.replace(old, new, 1)

old = """    if (g_every > 0 || g_keep || g_noinval || g_nomapsync || g_unbindtex || g_rtredir || g_texsync) {"""
new = """    if (g_every > 0 || g_keep || g_noinval || g_nomapsync || g_unbindtex || g_rtredir || g_texsync || g_rtblit) {"""
assert old in s
s = s.replace(old, new, 1)

old = """        if (g_rtredir) {
            if (!r_GetFbAttachment) r_GetFbAttachment = real("glGetFramebufferAttachmentParameteriv");"""
new = """        if (g_rtredir || g_rtblit) {
            if (!r_GetFbAttachment) r_GetFbAttachment = real("glGetFramebufferAttachmentParameteriv");"""
assert old in s
s = s.replace(old, new, 1)

open(p, "w", encoding="utf-8").write(s)
print("ok")
