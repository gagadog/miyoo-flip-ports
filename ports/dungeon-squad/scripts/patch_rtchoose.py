#!/usr/bin/env python3
"""Pick the render texture by how much is drawn into it (the scene RT gets the most draws), not by
its size (the window size is not available to the GL layer)."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "g_rtcand" in s:
    print("already patched"); raise SystemExit

old = """static GLuint g_rt, g_rt_tex;           // the game's render texture and its colour texture"""
new = """static GLuint g_rt, g_rt_tex;           // the game's render texture and its colour texture
typedef struct { GLuint fb; long n; } rtcand_t;
static rtcand_t g_rtcand[8]; static int g_rtcand_n;
static void choose_rt(void);"""
assert old in s
s = s.replace(old, new, 1)

# no size test: the candidate is chosen by draw count
old = """    if (type != 0x1702 || !w || !h) return 0;
    if (!g_win_w || !g_win_h) { g_win_w = w; g_win_h = h; }   // no window viewport seen: take the first one
    if (w != g_win_w || h != g_win_h) return 0;
    g_rt_tex = (GLuint)name;
    return name != 0;"""
new = """    if (type != 0x1702 || !w || !h || !name) return 0;
    g_rt_tex = (GLuint)name;
    return 1;"""
assert old in s
s = s.replace(old, new, 1)

# count the draws of every off-screen target
old = """    if (g_draws_max) log_draw(verts, (int)inst);
    if (g_keep == 2 && ++g_pass_draws <= g_keep_max) keep_read(g_cur_fb);"""
new = """    if (g_draws_max) log_draw(verts, (int)inst);
    if (g_keep == 2 && ++g_pass_draws <= g_keep_max) keep_read(g_cur_fb);
    if (g_rtredir && !g_rt && g_cur_fb) {
        int i;
        for (i = 0; i < g_rtcand_n; i++) if (g_rtcand[i].fb == g_cur_fb) break;
        if (i == g_rtcand_n && i < 8) g_rtcand[g_rtcand_n++] = (rtcand_t){ g_cur_fb, 0 };
        if (i < 8 && i < g_rtcand_n) g_rtcand[i].n++;
    }"""
assert old in s
s = s.replace(old, new, 1)

# the same for the cheap path (tracing off)
old = """    if (!ON) {
        if (g_keep == 2 && ++g_pass_draws <= g_keep_max) keep_read(g_cur_fb);
        return;
    }"""
new = """    if (!ON) {
        if (g_keep == 2 && ++g_pass_draws <= g_keep_max) keep_read(g_cur_fb);
        if (g_rtredir && !g_rt && g_cur_fb) {
            int i;
            for (i = 0; i < g_rtcand_n; i++) if (g_rtcand[i].fb == g_cur_fb) break;
            if (i == g_rtcand_n && i < 8) g_rtcand[g_rtcand_n++] = (rtcand_t){ g_cur_fb, 0 };
            if (i < 8 && i < g_rtcand_n) g_rtcand[i].n++;
        }
        return;
    }"""
assert old in s
s = s.replace(old, new, 1)

# choose after 90 frames, from the frame hook
old = """    if (g_rtredir) {
        static long rf;"""
new = """    if (g_rtredir && !g_rt) {
        static long rf;
        if (++rf == 90) choose_rt();
    }
    if (g_rtredir) {
        static long rf;"""
assert old in s
s = s.replace(old, new, 1)

# the chooser, before the frame hook
old = """static void *real(const char *name);
static void drain_errors(void);

static int is_scene_rt(GLuint fb)"""
new = """static void *real(const char *name);
static void drain_errors(void);

static int is_scene_rt(GLuint fb);

static void choose_rt(void)
{
    long best = 0;
    GLuint bfb = 0;
    for (int i = 0; i < g_rtcand_n; i++)
        if (g_rtcand[i].n > best) { best = g_rtcand[i].n; bfb = g_rtcand[i].fb; }
    if (!bfb) { fprintf(stderr, "[rtredirect] no render texture seen (no off-screen draws)\\n"); return; }
    GLint prev = 0;
    if (r_GetIntegerv) r_GetIntegerv(0x8CA6 /* GL_DRAW_FRAMEBUFFER_BINDING */, &prev);
    r_BindFramebuffer(0x8CA9 /* GL_DRAW_FRAMEBUFFER */, bfb);
    int ok = is_scene_rt(bfb);
    if (r_GetIntegerv) r_BindFramebuffer(0x8CA9, (GLuint)prev);
    if (ok) {
        g_rt = bfb;
        fprintf(stderr, "[rtredirect] framebuffer %u (texture %u, %ld draws in 90 frames) is drawn into the window instead\\n",
                bfb, g_rt_tex, best);
    } else fprintf(stderr, "[rtredirect] framebuffer %u (%ld draws) has no colour texture\\n", bfb, best);
}

static int is_scene_rt(GLuint fb)"""
assert old in s
s = s.replace(old, new, 1)

open(p, "w", encoding="utf-8").write(s)
print("ok")
