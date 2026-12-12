#!/usr/bin/env python3
"""UA_GL_KEEPMAX=<n>: in UA_GL_KEEPREAD=draw mode, drain only the first n draws of each pass."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "UA_GL_KEEPMAX" in s:
    print("already patched"); raise SystemExit

old = """static int g_keep, g_noinval, g_fix;   // UA_GL_KEEPREAD, UA_GL_NOINVAL, UA_GL_KEEPFIX"""
new = """static int g_keep, g_noinval, g_fix;   // UA_GL_KEEPREAD, UA_GL_NOINVAL, UA_GL_KEEPFIX
static int g_keep_max = 1 << 20;       // UA_GL_KEEPMAX: drains per pass
static int g_pass_draws;               // draws into the current target since it was bound"""
assert old in s
s = s.replace(old, new, 1)

old = """        if (g_keep == 1 && fb != g_cur_fb) keep_read(g_cur_fb);"""
new = """        if (g_keep == 1 && fb != g_cur_fb) keep_read(g_cur_fb);
        if (fb != g_cur_fb) g_pass_draws = 0;"""
assert old in s
s = s.replace(old, new, 1)

old = """    if (!ON) {
        if (g_keep == 2) keep_read(g_cur_fb);
        return;
    }"""
new = """    if (!ON) {
        if (g_keep == 2 && ++g_pass_draws <= g_keep_max) keep_read(g_cur_fb);
        return;
    }"""
assert old in s
s = s.replace(old, new, 1)

old = """    if (g_keep == 2) keep_read(g_cur_fb);
}"""
new = """    if (g_keep == 2 && ++g_pass_draws <= g_keep_max) keep_read(g_cur_fb);
}"""
assert old in s
s = s.replace(old, new, 1)

old = """    const char *fx = getenv("UA_GL_KEEPFIX");"""
new = """    { const char *km = getenv("UA_GL_KEEPMAX"); if (km && atoi(km) > 0) g_keep_max = atoi(km); }
    const char *fx = getenv("UA_GL_KEEPFIX");"""
assert old in s
s = s.replace(old, new, 1)

open(p, "w", encoding="utf-8").write(s)
print("ok")
