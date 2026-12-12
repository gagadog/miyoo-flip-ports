#!/usr/bin/env python3
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
dup = "static int g_pass_draws;               // draws into the current target since it was bound\n"
if s.count(dup) == 1:
    s = s.replace(dup, "", 1)
    # declare it before its first use
    anchor = "static int g_keep_every;               // UA_GL_KEEPEVERY: drain every n-th draw"
    s = s.replace(anchor, "static int g_pass_draws;               // draws into the current target since it was bound\n" + anchor, 1)
    open(p, "w", encoding="utf-8").write(s)
    print("ok")
else:
    print("dup count", s.count(dup))
