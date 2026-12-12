#!/usr/bin/env python3
"""keep_read: read the viewport's centre and quarter point (as the trace does), not (0,0);
and let UA_GL_KEEPREAD=draw work while tracing is off."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()

old = """    if (pbo && r_BindBuffer) r_BindBuffer(GL_PIXEL_PACK_BUFFER, 0);
    unsigned char px[4] = { 0, 0, 0, 0 };
    r_ReadPixels(0, 0, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, px);
    drain_errors();"""
new = """    if (pbo && r_BindBuffer) r_BindBuffer(GL_PIXEL_PACK_BUFFER, 0);
    GLint vp[4] = { 0, 0, 1, 1 };
    r_GetIntegerv(GL_VIEWPORT, vp);
    unsigned char px[4] = { 0, 0, 0, 0 };
    r_ReadPixels(vp[0] + vp[2] / 2, vp[1] + vp[3] / 2, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, px);
    r_ReadPixels(vp[0] + vp[2] / 4, vp[1] + vp[3] / 4, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, px);
    drain_errors();"""
assert old in s
s = s.replace(old, new, 1)

old = """static void draw(int which, long verts, long inst, int n, int indirect)
{
    if (!ON) return;"""
new = """static void draw(int which, long verts, long inst, int n, int indirect)
{
    if (!ON) {
        if (g_keep == 2) keep_read(g_cur_fb);
        return;
    }"""
assert old in s
s = s.replace(old, new, 1)

# keep mode must see framebuffer changes even when tracing is off
old = """        if (g_keep == 1 && fb != g_cur_fb) keep_read(g_cur_fb);"""
new = """        if (g_keep == 1 && fb != g_cur_fb) keep_read(g_cur_fb);"""
s = s.replace(old, new, 1)

open(p, "w", encoding="utf-8").write(s)
print("ok")
