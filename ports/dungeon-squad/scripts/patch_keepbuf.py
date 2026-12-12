#!/usr/bin/env python3
"""UA_GL_KEEPREAD=buf: drain a target before a dynamic buffer it was drawn from is overwritten
(Unity's dynamic geometry is a ring buffer), plus once before the swap."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "g_draws_since_drain" in s:
    print("already patched"); raise SystemExit

old = """static int g_keep, g_noinval, g_fix;   // UA_GL_KEEPREAD, UA_GL_NOINVAL, UA_GL_KEEPFIX"""
new = """static int g_keep, g_noinval, g_fix;   // UA_GL_KEEPREAD, UA_GL_NOINVAL, UA_GL_KEEPFIX
static long g_draws_since_drain;
static void keep_read(GLuint fb);
static void drain_before_upload(void)
{
    if (g_keep == 3 && g_draws_since_drain) { g_draws_since_drain = 0; keep_read(g_cur_fb); }
}"""
assert old in s
s = s.replace(old, new, 1)

# count the draws
old = """    if (g_rtredir && !g_rt && g_cur_fb) {
        int i;
        for (i = 0; i < g_rtcand_n; i++) if (g_rtcand[i].fb == g_cur_fb) break;
        if (i == g_rtcand_n && i < 8) g_rtcand[g_rtcand_n++] = (rtcand_t){ g_cur_fb, 0 };
        if (i < 8 && i < g_rtcand_n) g_rtcand[i].n++;
    }"""
new = """    if (g_rtredir && !g_rt && g_cur_fb) {
        int i;
        for (i = 0; i < g_rtcand_n; i++) if (g_rtcand[i].fb == g_cur_fb) break;
        if (i == g_rtcand_n && i < 8) g_rtcand[g_rtcand_n++] = (rtcand_t){ g_cur_fb, 0 };
        if (i < 8 && i < g_rtcand_n) g_rtcand[i].n++;
    }
    g_draws_since_drain++;"""
assert old in s, "draw count anchor"
s = s.replace(old, new, 1)

old = """    if (!ON) {
        if (g_keep == 2 && ++g_pass_draws <= g_keep_max) keep_read(g_cur_fb);"""
new = """    if (!ON) {
        if (g_keep == 2 && ++g_pass_draws <= g_keep_max) keep_read(g_cur_fb);
        g_draws_since_drain++;"""
assert old in s, "cheap draw anchor"
s = s.replace(old, new, 1)

# drain before the buffers are overwritten
old = """static void w_BufferData(GLenum t, GLsizeiptr s, const void *d, GLenum u)
{ r_BufferData(t, s, d, u);"""
new = """static void w_BufferData(GLenum t, GLsizeiptr s, const void *d, GLenum u)
{ drain_before_upload(); r_BufferData(t, s, d, u);"""
assert old in s
s = s.replace(old, new, 1)

old = """static void w_BufferSubData(GLenum t, GLintptr o, GLsizeiptr s, const void *d)
{ r_BufferSubData(t, o, s, d);"""
new = """static void w_BufferSubData(GLenum t, GLintptr o, GLsizeiptr s, const void *d)
{ drain_before_upload(); r_BufferSubData(t, o, s, d);"""
assert old in s
s = s.replace(old, new, 1)

old = """    if (g_nomapsync) a &= ~(GLbitfield)0x0020;      // GL_MAP_UNSYNCHRONIZED_BIT: the GPU may still read it"""
new = """    drain_before_upload();
    if (g_nomapsync) a &= ~(GLbitfield)0x0020;      // GL_MAP_UNSYNCHRONIZED_BIT: the GPU may still read it"""
assert old in s
s = s.replace(old, new, 1)

# buf mode: one drain before the swap
old = """    if (getenv("UA_GL_FORCE_READ") && *getenv("UA_GL_FORCE_READ") != '0') keep_read(g_cur_fb);"""
new = """    if (getenv("UA_GL_FORCE_READ") && *getenv("UA_GL_FORCE_READ") != '0') keep_read(g_cur_fb);
    if (g_keep == 3 && g_draws_since_drain) { g_draws_since_drain = 0; keep_read(g_cur_fb); }"""
assert old in s
s = s.replace(old, new, 1)

# parse "buf"
old = """    g_keep = kr && *kr && *kr != '0' ? (!strcmp(kr, "draw") ? 2 : (atoi(kr) > 0 ? atoi(kr) : 1)) : 0;"""
new = """    g_keep = kr && *kr && *kr != '0' ? (!strcmp(kr, "draw") ? 2 : !strcmp(kr, "buf") ? 3 : (atoi(kr) > 0 ? atoi(kr) : 1)) : 0;"""
assert old in s
s = s.replace(old, new, 1)

# buf mode needs the buffer wrappers registered
old = """        W("glBufferData", r_BufferData, w_BufferData);"""
new = """        W("glBufferData", r_BufferData, w_BufferData);"""
s = s.replace(old, new, 1)

open(p, "w", encoding="utf-8").write(s)
print("ok")
