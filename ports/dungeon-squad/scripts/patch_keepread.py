#!/usr/bin/env python3
"""Add UA_GL_KEEPREAD (force a 1-pixel readback of a framebuffer so the GPU resolves it)
and UA_GL_NOINVAL (ignore glInvalidateFramebuffer) to gltrace.c."""
import sys

p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()

if "UA_GL_KEEPREAD" in s:
    print("already patched")
    raise SystemExit

# ---- 1. globals + helper, placed after r_ReadPixels declaration block
anchor = "static void (*r_GetTexLevelParameteriv)(GLenum, GLint, GLenum, GLint *);"
helper = anchor + r'''

// ---- UA_GL_KEEPREAD: one pixel of a framebuffer read back, so the driver resolves what was
// drawn into it before the next target (or the present) uses it. 1 = when the target changes,
// 2 = after every draw. UA_GL_NOINVAL: glInvalidateFramebuffer/glDiscardFramebuffer ignored.
static int g_keep, g_noinval;

static void keep_read(GLuint fb)
{
    if (!r_ReadPixels || !r_GetIntegerv || !r_BindFramebuffer) return;
    GLint rfb = 0, pbo = 0;
    r_GetIntegerv(GL_READ_FRAMEBUFFER_BINDING, &rfb);
    r_GetIntegerv(GL_PIXEL_PACK_BUFFER_BINDING, &pbo);
    if ((GLuint)rfb != fb) r_BindFramebuffer(GL_READ_FRAMEBUFFER, fb);
    if (pbo && r_BindBuffer) r_BindBuffer(GL_PIXEL_PACK_BUFFER, 0);
    unsigned char px[4] = { 0, 0, 0, 0 };
    r_ReadPixels(0, 0, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, px);
    drain_errors();
    if (pbo && r_BindBuffer) r_BindBuffer(GL_PIXEL_PACK_BUFFER, (GLuint)pbo);
    if ((GLuint)rfb != fb) r_BindFramebuffer(GL_READ_FRAMEBUFFER, (GLuint)rfb);
}'''
assert anchor in s
s = s.replace(anchor, helper, 1)

# drain_errors is declared after -> move our helper after drain_errors instead: easier, forward declare
s = s.replace("static int g_keep, g_noinval;\n\nstatic void keep_read",
              "static int g_keep, g_noinval;\nstatic void drain_errors(void);\n\nstatic void keep_read", 1)

# ---- 2. framebuffer change: read the outgoing target
old = """    if ((t == GL_FRAMEBUFFER || t == GL_DRAW_FRAMEBUFFER) && (!g_have_thread || pthread_equal(pthread_self(), g_thread))) {
        if (fb != g_cur_fb) g_fb_described = 0;"""
new = """    if ((t == GL_FRAMEBUFFER || t == GL_DRAW_FRAMEBUFFER) && (!g_have_thread || pthread_equal(pthread_self(), g_thread))) {
        if (g_keep == 1 && fb != g_cur_fb) keep_read(g_cur_fb);
        if (fb != g_cur_fb) g_fb_described = 0;"""
assert old in s
s = s.replace(old, new, 1)

# ---- 3. after each draw
old = """    if (indirect) p->indirect += n;
    g_calls[which]++;
    if (g_draws_max) log_draw(verts, (int)inst);"""
new = """    if (indirect) p->indirect += n;
    g_calls[which]++;
    if (g_draws_max) log_draw(verts, (int)inst);
    if (g_keep == 2) keep_read(g_cur_fb);"""
assert old in s
s = s.replace(old, new, 1)

# ---- 4. after a blit
old = """    if (!ON) return;
    cur()->blits++;"""
new = """    if (g_keep == 1) keep_read(g_cur_fb);
    if (!ON) return;
    cur()->blits++;"""
assert old in s
s = s.replace(old, new, 1)

# ---- 5. invalidate becomes optional
old = """static void w_Invalidate(GLenum t, GLsizei n, const GLenum *a) { r_Invalidate(t, n, a); inval(t, n, a); }"""
new = """static void w_Invalidate(GLenum t, GLsizei n, const GLenum *a)
{ if (!g_noinval) r_Invalidate(t, n, a); inval(t, n, a); }"""
assert old in s
s = s.replace(old, new, 1)

old = """{ r_InvalidateSub(t, n, a, x, y, w, h); inval(t, n, a); }"""
new = """{ if (!g_noinval) r_InvalidateSub(t, n, a, x, y, w, h); inval(t, n, a); }"""
assert old in s
s = s.replace(old, new, 1)

old = """static void w_Discard(GLenum t, GLsizei n, const GLenum *a) { r_Discard(t, n, a); inval(t, n, a); }"""
new = """static void w_Discard(GLenum t, GLsizei n, const GLenum *a)
{ if (!g_noinval) r_Discard(t, n, a); inval(t, n, a); }"""
assert old in s
s = s.replace(old, new, 1)

# ---- 6. install the shims when KEEPREAD or NOINVAL is set, even without UA_GL_TRACE
old = """    const char *e = getenv("UA_GL_TRACE");
    g_every = e ? atof(e) : 0;
    if (g_every > 0) {"""
new = """    const char *e = getenv("UA_GL_TRACE");
    g_every = e ? atof(e) : 0;
    const char *kr = getenv("UA_GL_KEEPREAD");
    g_keep = kr && *kr && *kr != '0' ? (!strcmp(kr, "draw") ? 2 : atoi(kr)) : 0;
    const char *ni = getenv("UA_GL_NOINVAL");
    g_noinval = ni && *ni && *ni != '0';
    if (g_every > 0 || g_keep || g_noinval) {"""
assert old in s
s = s.replace(old, new, 1)

# draws_max env parsing must not leak into keep-only mode: it is only read when tracing
old = """        const char *d = getenv("UA_GL_TRACE_DRAWS");
        g_draws_max = d ? atoi(d) : 0;"""
new = """        const char *d = getenv("UA_GL_TRACE_DRAWS");
        g_draws_max = d && g_every > 0 ? atoi(d) : 0;"""
assert old in s
s = s.replace(old, new, 1)

# keep mode needs r_BindBuffer too
old = """            r_BindBuffer = real("glBindBuffer");"""
new = """            r_BindBuffer = real("glBindBuffer");"""
s = s.replace(old, new, 1)

old = """        if (g_draws_max > 0) {
            r_GetFloatv = real("glGetFloatv");"""
new = """        if (g_keep && !r_BindBuffer) {
            r_BindBuffer = real("glBindBuffer");
            drain_errors();
        }
        if (g_draws_max > 0) {
            r_GetFloatv = real("glGetFloatv");"""
assert old in s
s = s.replace(old, new, 1)

# the log line mentions only tracing; make it say when the reads/invalidate are on
old = """        fprintf(stderr, "[gl] tracing one frame every %g s%s (%d entry points)%s\\n", g_every, from, k,"""
new = """        if (g_keep || g_noinval)
            fprintf(stderr, "[gl] keepread %d noinval %d (%d entry points)\\n", g_keep, g_noinval, k);
        if (g_every > 0)
        fprintf(stderr, "[gl] tracing one frame every %g s%s (%d entry points)%s\\n", g_every, from, k,"""
assert old in s
s = s.replace(old, new, 1)

open(p, "w", encoding="utf-8").write(s)
print("patched gltrace.c")
