#!/usr/bin/env python3
"""UA_GL_UNBINDTEX=1: when a framebuffer is made the draw target, every texture unit that still has
its colour attachment bound is unbound (a feedback loop: Mali's blob may then never render it)."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "UA_GL_UNBINDTEX" in s:
    print("already patched"); raise SystemExit

old = """static int g_keep, g_noinval, g_fix;   // UA_GL_KEEPREAD, UA_GL_NOINVAL, UA_GL_KEEPFIX"""
new = """static int g_keep, g_noinval, g_fix;   // UA_GL_KEEPREAD, UA_GL_NOINVAL, UA_GL_KEEPFIX
static int g_unbindtex;                // UA_GL_UNBINDTEX
static void (*r_BindTexture2)(GLenum, GLuint);"""
assert old in s
s = s.replace(old, new, 1)

# helper, right before keep_read
old = """static void *real(const char *name);
static void keep_read(GLuint fb)"""
new = """static void *real(const char *name);

// the draw target's colour texture, still bound for sampling anywhere: unbind it
static void unbind_target_texture(GLuint fb)
{
    if (!fb || !g_unbindtex || !r_GetFbAttachment || !r_ActiveTexture || !r_GetIntegerv || !r_BindTexture2) return;
    GLint type = 0, name = 0;
    r_GetFbAttachment(GL_DRAW_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_FRAMEBUFFER_ATTACHMENT_OBJECT_TYPE, &type);
    if (type != 0x1702 /* GL_TEXTURE */) { drain_errors(); return; }
    r_GetFbAttachment(GL_DRAW_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_FRAMEBUFFER_ATTACHMENT_OBJECT_NAME, &name);
    drain_errors();
    if (!name) return;
    GLint prev = 0, hit = 0;
    r_GetIntegerv(GL_ACTIVE_TEXTURE, &prev);
    for (int u = 0; u < 8; u++) {
        GLint t = 0;
        r_ActiveTexture(GL_TEXTURE0 + u);
        r_GetIntegerv(GL_TEXTURE_BINDING_2D, &t);
        if (t == (GLint)name) { r_BindTexture2(GL_TEXTURE_2D, 0); hit++; }
    }
    r_ActiveTexture((GLenum)prev);
    if (hit && getenv("UA_GL_UNBINDTEX_LOG")) fprintf(stderr, "[gl] unbound target texture %d on %d unit(s)\\n", name, hit);
}

static void keep_read(GLuint fb)"""
assert old in s
s = s.replace(old, new, 1)

old = """        if (g_keep == 1 && fb != g_cur_fb) keep_read(g_cur_fb);"""
new = """        if (g_keep == 1 && fb != g_cur_fb) keep_read(g_cur_fb);
        if (fb != g_cur_fb) unbind_target_texture(fb);"""
assert old in s
s = s.replace(old, new, 1)

old = """    const char *nms = getenv("UA_GL_NOMAPSYNC");"""
new = """    const char *nms = getenv("UA_GL_NOMAPSYNC");
    { const char *ub = getenv("UA_GL_UNBINDTEX"); g_unbindtex = ub && *ub && *ub != '0'; }"""
assert old in s
s = s.replace(old, new, 1)

old = """    if (g_every > 0 || g_keep || g_noinval || g_nomapsync) {"""
new = """    if (g_every > 0 || g_keep || g_noinval || g_nomapsync || g_unbindtex) {"""
assert old in s
s = s.replace(old, new, 1)

old = """        if (g_keep && !r_BindBuffer) {"""
new = """        if (g_unbindtex) {
            r_BindTexture2 = real("glBindTexture");
            if (!r_GetFbAttachment) r_GetFbAttachment = real("glGetFramebufferAttachmentParameteriv");
            if (!r_ActiveTexture) r_ActiveTexture = real("glActiveTexture");
        }
        if (g_keep && !r_BindBuffer) {"""
assert old in s
s = s.replace(old, new, 1)

open(p, "w", encoding="utf-8").write(s)
print("ok")
