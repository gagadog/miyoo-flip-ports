#!/usr/bin/env python3
"""UA_GL_RTREDIRECT=1: the game's full-size render texture is, in effect, the window: draws bound to
it are bound to the window instead, and the final full-screen blit that samples it is left out.
(Workaround for the Mali blob losing every draw into a texture-backed framebuffer.)"""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "UA_GL_RTREDIRECT" in s:
    print("already patched"); raise SystemExit

old = """static int g_keep, g_noinval, g_fix;   // UA_GL_KEEPREAD, UA_GL_NOINVAL, UA_GL_KEEPFIX"""
new = """static int g_keep, g_noinval, g_fix;   // UA_GL_KEEPREAD, UA_GL_NOINVAL, UA_GL_KEEPFIX
static int g_rtredir;                   // UA_GL_RTREDIRECT
static GLuint g_rt, g_rt_tex;           // the game's render texture and its colour texture
static int g_win_w, g_win_h;            // the window's size, from the viewport used with framebuffer 0
static long g_skipped;"""
assert old in s
s = s.replace(old, new, 1)

# --- helpers, before keep_read (after the real() forward declaration)
old = """static void *real(const char *name);

// the draw target's colour texture, still bound for sampling anywhere: unbind it"""
new = """static void *real(const char *name);
static void drain_errors(void);

static int is_scene_rt(GLuint fb)
{
    if (!fb || !r_GetFbAttachment || !r_GetTexLevelParameteriv || !g_win_w || !g_win_h) return 0;
    GLint type = 0, name = 0, w = 0, h = 0;
    r_GetFbAttachment(GL_DRAW_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_FRAMEBUFFER_ATTACHMENT_OBJECT_TYPE, &type);
    if (type != 0x1702 /* GL_TEXTURE */) { drain_errors(); return 0; }
    r_GetFbAttachment(GL_DRAW_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_FRAMEBUFFER_ATTACHMENT_OBJECT_NAME, &name);
    r_GetTexLevelParameteriv(0x0DE1 /* GL_TEXTURE_2D */, 0, 0x1000 /* WIDTH */, &w);
    r_GetTexLevelParameteriv(0x0DE1, 0, 0x1001 /* HEIGHT */, &h);
    drain_errors();
    if (w != g_win_w || h != g_win_h) return 0;
    g_rt_tex = (GLuint)name;
    return 1;
}

// the final blit: 3 vertices into the window, sampling the render texture we redirected
static int skip_blit(GLsizei count)
{
    if (!g_rt || g_cur_fb != 0 || count != 3 || !r_GetIntegerv || !r_ActiveTexture) return 0;
    GLint prev = 0;
    r_GetIntegerv(GL_ACTIVE_TEXTURE, &prev);
    int hit = 0;
    for (int u = 0; u < 8 && !hit; u++) {
        GLint t = 0;
        r_ActiveTexture(GL_TEXTURE0 + u);
        r_GetIntegerv(GL_TEXTURE_BINDING_2D, &t);
        if ((GLuint)t == g_rt_tex) hit = 1;
    }
    r_ActiveTexture((GLenum)prev);
    if (hit) g_skipped++;
    return hit;
}

// the draw target's colour texture, still bound for sampling anywhere: unbind it"""
assert old in s
s = s.replace(old, new, 1)

# --- framebuffer bind: redirect the scene RT to the window
old = """static void w_BindFramebuffer(GLenum t, GLuint fb)
{
    r_BindFramebuffer(t, fb);"""
new = """static void w_BindFramebuffer(GLenum t, GLuint fb)
{
    if (g_rtredir && (t == GL_FRAMEBUFFER || t == GL_DRAW_FRAMEBUFFER) &&
        (!g_have_thread || pthread_equal(pthread_self(), g_thread)) && fb != 0) {
        if (!g_rt && is_scene_rt(fb)) {
            g_rt = fb;
            fprintf(stderr, "[rtredirect] framebuffer %u (texture %u, %dx%d) is drawn into the window instead\\n",
                    fb, g_rt_tex, g_win_w, g_win_h);
        }
        if (fb == g_rt) fb = 0;
    }
    r_BindFramebuffer(t, fb);"""
assert old in s
s = s.replace(old, new, 1)

# --- the window's size from the viewport of framebuffer 0
old = """static void w_Viewport(GLint x, GLint y, GLsizei w, GLsizei h)
{
    r_Viewport(x, y, w, h);"""
new = """static void w_Viewport(GLint x, GLint y, GLsizei w, GLsizei h)
{
    if (g_rtredir && g_cur_fb == 0 && w > 0 && h > 0) { g_win_w = w; g_win_h = h; }
    r_Viewport(x, y, w, h);"""
assert old in s
s = s.replace(old, new, 1)

# --- leave the blit out
old = """static void w_DrawArrays(GLenum m, GLint f, GLsizei c) { FILL(r_DrawArrays(m, f, c)); r_DrawArrays(m, f, c); draw(D_DrawArrays, c, 1, 1, 0); }"""
new = """static void w_DrawArrays(GLenum m, GLint f, GLsizei c)
{ if (skip_blit(c)) return; FILL(r_DrawArrays(m, f, c)); r_DrawArrays(m, f, c); draw(D_DrawArrays, c, 1, 1, 0); }"""
assert old in s
s = s.replace(old, new, 1)

old = """static void w_DrawElements(GLenum m, GLsizei c, GLenum t, const void *i) { FILL(r_DrawElements(m, c, t, i)); r_DrawElements(m, c, t, i); draw(D_DrawElements, c, 1, 1, 0); }"""
new = """static void w_DrawElements(GLenum m, GLsizei c, GLenum t, const void *i)
{ if (skip_blit(c)) return; FILL(r_DrawElements(m, c, t, i)); r_DrawElements(m, c, t, i); draw(D_DrawElements, c, 1, 1, 0); }"""
assert old in s
s = s.replace(old, new, 1)

# --- parse and register
old = """    const char *nms = getenv("UA_GL_NOMAPSYNC");"""
new = """    const char *nms = getenv("UA_GL_NOMAPSYNC");
    { const char *rr = getenv("UA_GL_RTREDIRECT"); g_rtredir = rr && *rr && *rr != '0'; }"""
assert old in s
s = s.replace(old, new, 1)

old = """    if (g_every > 0 || g_keep || g_noinval || g_nomapsync || g_unbindtex) {"""
new = """    if (g_every > 0 || g_keep || g_noinval || g_nomapsync || g_unbindtex || g_rtredir) {"""
assert old in s
s = s.replace(old, new, 1)

old = """        if (g_unbindtex) {"""
new = """        if (g_rtredir) {
            if (!r_GetFbAttachment) r_GetFbAttachment = real("glGetFramebufferAttachmentParameteriv");
            if (!r_GetTexLevelParameteriv) r_GetTexLevelParameteriv = real("glGetTexLevelParameteriv");
            if (!r_ActiveTexture) r_ActiveTexture = real("glActiveTexture");
        }
        if (g_unbindtex) {"""
assert old in s
s = s.replace(old, new, 1)

open(p, "w", encoding="utf-8").write(s)
print("ok")
