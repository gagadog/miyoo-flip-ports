#!/usr/bin/env python3
"""UA_GL_KEEPFIX=copyfull: resolve a whole target with one glCopyTexSubImage2D into a texture of the
same size (used with UA_GL_KEEPREAD=pass/full)."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "g_fix == 5" in s:
    print("already patched"); raise SystemExit

old = """    if (g_fix == 4) {                       // 1 pixel copied framebuffer -> texture: a tile resolve"""
new = """    if (g_fix == 4 || g_fix == 5) {         // copied framebuffer -> texture: a tile resolve
        GLint cw = g_fix == 5 ? vp[2] : 1, ch = g_fix == 5 ? vp[3] : 1;
        GLint cx = g_fix == 5 ? 0 : vp[0] + vp[2] / 2, cy = g_fix == 5 ? 0 : vp[1] + vp[3] / 2;"""
assert old in s
s = s.replace(old, new, 1)

old = """            if (!tex) {
                r_GenTex(1, &tex);
                r_BindTex(0x0DE1, tex);
                r_TexImg(0x0DE1, 0, GL_RGBA, 1, 1, 0, GL_RGBA, GL_UNSIGNED_BYTE, NULL);
            } else r_BindTex(0x0DE1, tex);
            r_CopySub(0x0DE1, 0, 0, 0, vp[0] + vp[2] / 2, vp[1] + vp[3] / 2, 1, 1);"""
new = """            static GLint tex_w, tex_h;
            if (!tex || tex_w < cw || tex_h < ch) {
                if (!tex) r_GenTex(1, &tex);
                tex_w = cw > tex_w ? cw : tex_w;
                tex_h = ch > tex_h ? ch : tex_h;
                r_BindTex(0x0DE1, tex);
                r_TexImg(0x0DE1, 0, GL_RGBA, tex_w, tex_h, 0, GL_RGBA, GL_UNSIGNED_BYTE, NULL);
            } else r_BindTex(0x0DE1, tex);
            r_CopySub(0x0DE1, 0, 0, 0, cx, cy, cw, ch);"""
assert old in s
s = s.replace(old, new, 1)

old = """                      : !strcmp(fx, "copy") ? 4 : atoi(fx)) : 0;"""
new = """                      : !strcmp(fx, "copy") ? 4 : !strcmp(fx, "copyfull") ? 5 : atoi(fx)) : 0;"""
assert old in s
s = s.replace(old, new, 1)

open(p, "w", encoding="utf-8").write(s)
print("ok")
