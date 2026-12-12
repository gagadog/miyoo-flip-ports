#!/usr/bin/env python3
"""UA_GL_TEXSYNC=1: glFinish after a texture upload, so the driver has the texels before they are sampled."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "g_texsync" in s:
    print("already patched"); raise SystemExit

old = """static int g_keep, g_noinval, g_fix;   // UA_GL_KEEPREAD, UA_GL_NOINVAL, UA_GL_KEEPFIX"""
new = """static int g_keep, g_noinval, g_fix;   // UA_GL_KEEPREAD, UA_GL_NOINVAL, UA_GL_KEEPFIX
static int g_texsync;
static void tex_sync(void)
{
    if (!g_texsync) return;
    static void (*f)(void);
    static int tried;
    if (!tried) { tried = 1; f = (void (*)(void))real("glFinish"); }
    if (f) f();
}"""
assert old in s
s = s.replace(old, new, 1)

pairs = [
 ("{ r_TexImage2D(t, l, f, w, h, b, fm, ty, p); if (ON && p) g_tex_bytes += (long)w * h * 4; }",
  "{ r_TexImage2D(t, l, f, w, h, b, fm, ty, p); if (ON && p) g_tex_bytes += (long)w * h * 4; tex_sync(); }"),
 ("{ r_TexSubImage2D(t, l, x, y, w, h, f, ty, p); if (ON) g_tex_bytes += (long)w * h * 4; }",
  "{ r_TexSubImage2D(t, l, x, y, w, h, f, ty, p); if (ON) g_tex_bytes += (long)w * h * 4; tex_sync(); }"),
 ("{ r_CompressedTexImage2D(t, l, f, w, h, b, s, d); if (ON) g_tex_bytes += s; }",
  "{ r_CompressedTexImage2D(t, l, f, w, h, b, s, d); if (ON) g_tex_bytes += s; tex_sync(); }"),
 ("{ r_CompressedTexSubImage2D(t, l, x, y, w, h, f, s, d); if (ON) g_tex_bytes += s; }",
  "{ r_CompressedTexSubImage2D(t, l, x, y, w, h, f, s, d); if (ON) g_tex_bytes += s; tex_sync(); }"),
]
for a, b in pairs:
    assert a in s, a[:40]
    s = s.replace(a, b, 1)

old = """    { const char *kf = getenv("UA_GL_KEEPFAST");"""
new = """    { const char *ts = getenv("UA_GL_TEXSYNC"); g_texsync = ts && *ts && *ts != '0'; }
    { const char *kf = getenv("UA_GL_KEEPFAST");"""
assert old in s
s = s.replace(old, new, 1)

old = """    if (g_every > 0 || g_keep || g_noinval || g_nomapsync || g_unbindtex || g_rtredir) {"""
new = """    if (g_every > 0 || g_keep || g_noinval || g_nomapsync || g_unbindtex || g_rtredir || g_texsync) {"""
assert old in s
s = s.replace(old, new, 1)

open(p, "w", encoding="utf-8").write(s)
print("ok")
