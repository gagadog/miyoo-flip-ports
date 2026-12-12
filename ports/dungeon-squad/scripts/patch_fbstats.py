#!/usr/bin/env python3
"""UA_GL_FBSTATS=1: every 60 frames, how many draws each framebuffer received."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "g_fbstats" in s:
    print("already patched"); raise SystemExit

old = """static int g_rtredir;                   // UA_GL_RTREDIRECT"""
new = """static int g_fbstats;                   // UA_GL_FBSTATS
static int g_rtredir;                   // UA_GL_RTREDIRECT"""
assert old in s
s = s.replace(old, new, 1)

# one helper used by both draw paths
old = """static long g_draws_since_drain;"""
new = """static long g_draws_since_drain;
static void note_draw(void);"""
assert old in s
s = s.replace(old, new, 1)

n = s.count("    g_draws_since_drain++;\n")
assert n == 2, n
s = s.replace("    g_draws_since_drain++;\n", "    note_draw();\n")

# the helper, before draw()
old = """static void draw(int which, long verts, long inst, int n, int indirect)"""
new = """static void note_draw(void)
{
    g_draws_since_drain++;
    if (g_fbstats && g_cur_fb) {
        int i;
        for (i = 0; i < g_rtcand_n; i++) if (g_rtcand[i].fb == g_cur_fb) break;
        if (i == g_rtcand_n && i < 8) g_rtcand[g_rtcand_n++] = (rtcand_t){ g_cur_fb, 0 };
        if (i < 8 && i < g_rtcand_n) g_rtcand[i].n++;
    }
}

static void draw(int which, long verts, long inst, int n, int indirect)"""
assert old in s
s = s.replace(old, new, 1)

old = """    if (g_rtredir && !g_rt) {
        static long rf;
        if (++rf == 90) choose_rt();
    }"""
new = """    if (g_fbstats) {
        static long fs;
        if (++fs % 60 == 0) {
            for (int i = 0; i < g_rtcand_n; i++)
                fprintf(stderr, "[fbstats] fb%u %.1f draws/frame\\n", g_rtcand[i].fb, (double)g_rtcand[i].n / 60.0);
            for (int i = 0; i < g_rtcand_n; i++) g_rtcand[i].n = 0;
        }
    }
    if (g_rtredir && !g_rt) {
        static long rf;
        if (++rf == 90) choose_rt();
    }"""
assert old in s
s = s.replace(old, new, 1)

old = """    { const char *rr = getenv("UA_GL_RTREDIRECT"); g_rtredir = rr && *rr && *rr != '0'; }"""
new = """    { const char *rr = getenv("UA_GL_RTREDIRECT"); g_rtredir = rr && *rr && *rr != '0'; }
    { const char *fs2 = getenv("UA_GL_FBSTATS"); g_fbstats = fs2 && *fs2 && *fs2 != '0'; }"""
assert old in s
s = s.replace(old, new, 1)

old = """    if (g_every > 0 || g_keep || g_noinval || g_nomapsync || g_unbindtex || g_rtredir || g_texsync) {"""
new = """    if (g_every > 0 || g_keep || g_noinval || g_nomapsync || g_unbindtex || g_rtredir || g_texsync || g_fbstats) {"""
assert old in s
s = s.replace(old, new, 1)

open(p, "w", encoding="utf-8").write(s)
print("ok")
