#!/usr/bin/env python3
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "is drawn into the window instead" not in s:
    print("rtredirect not applied"); raise SystemExit

old = """static void w_BindFramebuffer(GLenum t, GLuint fb)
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
    r_BindFramebuffer(t, fb);
    if ((t == GL_FRAMEBUFFER || t == GL_DRAW_FRAMEBUFFER) && (!g_have_thread || pthread_equal(pthread_self(), g_thread))) {"""
new = """static void w_BindFramebuffer(GLenum t, GLuint fb)
{
    r_BindFramebuffer(t, fb);
    if ((t == GL_FRAMEBUFFER || t == GL_DRAW_FRAMEBUFFER) && (!g_have_thread || pthread_equal(pthread_self(), g_thread))) {
        if (g_rtredir && fb != 0) {
            if (!g_rt && is_scene_rt(fb)) {
                g_rt = fb;
                fprintf(stderr, "[rtredirect] framebuffer %u (texture %u, %dx%d) is drawn into the window instead\\n",
                        fb, g_rt_tex, g_win_w, g_win_h);
            }
            if (fb == g_rt) { fb = 0; r_BindFramebuffer(t, 0); }
        }"""
assert old in s
s = s.replace(old, new, 1)

# how many blits are left out, once a second
old = """    if (g_keep) {
        static long frames, drains, acc;"""
new = """    if (g_rtredir) {
        static long rf;
        if (++rf % 60 == 0) {
            fprintf(stderr, "[rtredirect] %ld blits left out in 60 frames, rt %u\\n", g_skipped, g_rt);
            g_skipped = 0;
        }
    }
    if (g_keep) {
        static long frames, drains, acc;"""
assert old in s
s = s.replace(old, new, 1)

open(p, "w", encoding="utf-8").write(s)
print("ok")
