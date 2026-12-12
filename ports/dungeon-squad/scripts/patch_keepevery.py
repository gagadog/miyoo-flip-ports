#!/usr/bin/env python3
"""UA_GL_KEEPEVERY=<n>: drain every n-th draw (instead of every draw)."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "g_keep_every" in s:
    print("already patched"); raise SystemExit

old = """static int g_keep_max = 1 << 20;       // UA_GL_KEEPMAX: drains per pass"""
new = """static int g_keep_max = 1 << 20;       // UA_GL_KEEPMAX: drains per pass
static int g_keep_every;               // UA_GL_KEEPEVERY: drain every n-th draw
static void maybe_drain_draw(void)
{
    if (g_keep != 2) return;
    ++g_pass_draws;
    if (g_keep_every > 0 ? (g_pass_draws % g_keep_every == 0) : (g_pass_draws <= g_keep_max))
        keep_read(g_cur_fb);
}"""
assert old in s
s = s.replace(old, new, 1)

n = s.count("if (g_keep == 2 && ++g_pass_draws <= g_keep_max) keep_read(g_cur_fb);")
assert n == 2, n
s = s.replace("if (g_keep == 2 && ++g_pass_draws <= g_keep_max) keep_read(g_cur_fb);", "maybe_drain_draw();")

old = """    { const char *km = getenv("UA_GL_KEEPMAX"); if (km && atoi(km) > 0) g_keep_max = atoi(km); }"""
new = """    { const char *km = getenv("UA_GL_KEEPMAX"); if (km && atoi(km) > 0) g_keep_max = atoi(km); }
    { const char *ke = getenv("UA_GL_KEEPEVERY"); if (ke && atoi(ke) > 0) g_keep_every = atoi(ke); }"""
assert old in s
s = s.replace(old, new, 1)

open(p, "w", encoding="utf-8").write(s)
print("ok")
