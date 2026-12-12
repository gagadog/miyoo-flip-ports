#!/bin/bash
cd /home/wang/portmaster-unity/runtime/host || exit 1
python3 - <<'EOF'
p = "gltrace.c"
s = open(p, encoding="utf-8").read()
checks = [
 "static int g_rtredir;                   // UA_GL_RTREDIRECT",
 "static long g_draws_since_drain;",
 "    g_draws_since_drain++;\n",
 "static void draw(int which, long verts, long inst, int n, int indirect)",
 "    if (g_rtredir && !g_rt) {\n        static long rf;\n        if (++rf == 90) choose_rt();\n    }",
 "    { const char *rr = getenv(\"UA_GL_RTREDIRECT\"); g_rtredir = rr && *rr && *rr != '0'; }",
 "    if (g_every > 0 || g_keep || g_noinval || g_nomapsync || g_unbindtex || g_rtredir || g_texsync || g_rtblit) {",
]
for c in checks:
    print(s.count(c), repr(c[:50]))
EOF
