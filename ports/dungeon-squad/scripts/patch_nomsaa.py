#!/usr/bin/env python3
"""UA_GL_NOMSAA=1: render single-sampled (glRenderbufferStorageMultisample -> glRenderbufferStorage,
glFramebufferTexture2DMultisampleEXT -> glFramebufferTexture2D), logging the first uses."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "g_nomsaa" in s:
    print("already patched"); raise SystemExit

old = """static int g_keep, g_noinval, g_fix;   // UA_GL_KEEPREAD, UA_GL_NOINVAL, UA_GL_KEEPFIX"""
new = """static int g_keep, g_noinval, g_fix;   // UA_GL_KEEPREAD, UA_GL_NOINVAL, UA_GL_KEEPFIX
static int g_nomsaa;
static void (*r_RbStorage)(GLenum, GLenum, GLsizei, GLsizei);
static void (*r_RbStorageMs)(GLenum, GLsizei, GLenum, GLsizei, GLsizei);
static void (*r_FbTexMs)(GLenum, GLenum, GLenum, GLuint, GLint, GLsizei);
static void w_RbStorageMs(GLenum t, GLsizei n, GLenum f, GLsizei w, GLsizei h)
{
    static int logged;
    if (!logged) { logged = 1; fprintf(stderr, "[nomsaa] glRenderbufferStorageMultisample(%d samples) -> single\\n", (int)n); }
    if (g_nomsaa && r_RbStorage) { r_RbStorage(t, f, w, h); return; }
    if (r_RbStorageMs) r_RbStorageMs(t, n, f, w, h);
}
static void w_FbTexMs(GLenum t, GLenum a, GLenum tt, GLuint tex, GLint lvl, GLsizei n)
{
    static int logged;
    if (!logged) { logged = 1; fprintf(stderr, "[nomsaa] glFramebufferTexture2DMultisampleEXT(%d samples)\\n", (int)n); }
    if (g_nomsaa) { if (r_FbTex) r_FbTex(t, a, tt, tex, lvl); return; }
    if (r_FbTexMs) r_FbTexMs(t, a, tt, tex, lvl, n);
}"""
assert old in s
s = s.replace(old, new, 1)

# r_FbTex must be declared before this point: it is declared later; add a forward declaration
s = s.replace("static int g_nomsaa;\nstatic void (*r_RbStorage)",
              "static void (*r_FbTex)(GLenum, GLenum, GLenum, GLuint, GLint);\nstatic int g_nomsaa;\nstatic void (*r_RbStorage)", 1)

old = """    { const char *rr = getenv("UA_GL_RTREDIRECT"); g_rtredir = rr && *rr && *rr != '0'; }"""
new = """    { const char *rr = getenv("UA_GL_RTREDIRECT"); g_rtredir = rr && *rr && *rr != '0'; }
    { const char *nm2 = getenv("UA_GL_NOMSAA"); g_nomsaa = nm2 && *nm2 && *nm2 != '0'; }"""
assert old in s
s = s.replace(old, new, 1)

old = """    if (g_every > 0 || g_keep || g_noinval || g_nomapsync || g_unbindtex || g_rtredir || g_texsync || g_fbstats) {"""
new = """    if (g_every > 0 || g_keep || g_noinval || g_nomapsync || g_unbindtex || g_rtredir || g_texsync || g_fbstats || g_nomsaa) {"""
assert old in s
s = s.replace(old, new, 1)

old = """        W("glBufferData", r_BufferData, w_BufferData);"""
new = """        W("glBufferData", r_BufferData, w_BufferData);
        {
            static so_shim ms[4];
            int mk = 0;
            r_RbStorage = (void (*)(GLenum, GLenum, GLsizei, GLsizei))real("glRenderbufferStorage");
            r_FbTex = (void (*)(GLenum, GLenum, GLenum, GLuint, GLint))real("glFramebufferTexture2D");
            if ((r_RbStorageMs = (void (*)(GLenum, GLsizei, GLenum, GLsizei, GLsizei))real("glRenderbufferStorageMultisample")))
                ms[mk++] = (so_shim){ "glRenderbufferStorageMultisample", (void *)w_RbStorageMs };
            if ((r_RbStorageMs = (void (*)(GLenum, GLsizei, GLenum, GLsizei, GLsizei))real("glRenderbufferStorageMultisampleANGLE")))
                ms[mk++] = (so_shim){ "glRenderbufferStorageMultisampleANGLE", (void *)w_RbStorageMs };
            r_FbTexMs = (void (*)(GLenum, GLenum, GLenum, GLuint, GLint, GLsizei))real("glFramebufferTexture2DMultisampleEXT");
            if (r_FbTexMs) ms[mk++] = (so_shim){ "glFramebufferTexture2DMultisampleEXT", (void *)w_FbTexMs };
            for (int i = 0; i < mk; i++) g_shims[k++] = ms[i];
        }"""
assert old in s
s = s.replace(old, new, 1)

open(p, "w", encoding="utf-8").write(s)
print("ok")
