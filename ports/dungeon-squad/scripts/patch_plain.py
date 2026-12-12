#!/usr/bin/env python3
p = "/home/wang/portmaster-unity/runtime/host/ua_host.c"
s = open(p, encoding="utf-8").read()
if "UA_GL_PLAIN" in s:
    print("already patched")
    raise SystemExit
old = """    so_add_shims(glmemo_table(after_glmemo));                 // UA_GL_MEMO: above all of them
    so_add_shims(rec);
    so_add_shims(idle);
    so_add_shims(g_rename_shims);
    so_add_shims(g_pass_shims);
    so_add_shims(g_spec_shims);
    so_add_shims(g_glopt_shims);
    so_add_shims(g_state_shims);
    so_add_shims(g_arena_shims);
    so_add_shims(g_persist_shims);
    so_add_shims(g_present_shims);"""
new = """    /* UA_GL_PLAIN=1: skip every optimisation layer (diagnostic for URP 2D) */
    if (!(getenv("UA_GL_PLAIN") && *getenv("UA_GL_PLAIN") != '0')) {
        so_add_shims(glmemo_table(after_glmemo));             // UA_GL_MEMO: above all of them
        so_add_shims(rec);
        so_add_shims(idle);
        so_add_shims(g_rename_shims);
        so_add_shims(g_pass_shims);
        so_add_shims(g_spec_shims);
        so_add_shims(g_glopt_shims);
        so_add_shims(g_state_shims);
        so_add_shims(g_arena_shims);
        so_add_shims(g_persist_shims);
    }
    so_add_shims(g_present_shims);"""
if old not in s:
    raise SystemExit("anchor not found")
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8").write(s)
print("patched ua_host.c")
