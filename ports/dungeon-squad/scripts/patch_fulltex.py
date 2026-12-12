#!/usr/bin/env python3
"""full mode: read the whole colour texture of the target (not just the viewport), and log the sizes once."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "g_full_logged" in s:
    print("already patched"); raise SystemExit

old = """    if (g_keep == 4) {                       // the whole surface, into a buffer: every tile resolved"""
new = """    if (g_keep == 4) {                       // the whole surface, into a buffer: every tile resolved
        GLint tw = vp[2], th = vp[3];
        if (fb && r_GetFbAttachment && r_GetTexLevelParameteriv) {
            GLint ty = 0, nm = 0;
            r_GetFbAttachment(GL_DRAW_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_FRAMEBUFFER_ATTACHMENT_OBJECT_TYPE, &ty);
            if (ty == 0x1702) {
                GLint w2 = 0, h2 = 0;
                r_GetFbAttachment(GL_DRAW_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_FRAMEBUFFER_ATTACHMENT_OBJECT_NAME, &nm);
                r_GetTexLevelParameteriv(0x0DE1, 0, 0x1000, &w2);
                r_GetTexLevelParameteriv(0x0DE1, 0, 0x1001, &h2);
                if (w2 > 0 && h2 > 0) { tw = w2; th = h2; }
            }
            drain_errors();
            static int logged;
            if (!logged && getenv("UA_GL_KEEPDEBUG")) {
                logged = 1;
                fprintf(stderr, "[keep] full: fb%u texture %d %dx%d, viewport %dx%d+%d+%d\\n", fb, nm, tw, th,
                        vp[2], vp[3], vp[0], vp[1]);
            }
        }"""
assert old in s
s = s.replace(old, new, 1)

old = """            static long long pbo_size;
            long long want = (long long)vp[2] * vp[3] * 4;"""
new = """            static long long pbo_size;
            long long want = (long long)tw * th * 4;"""
assert old in s
s = s.replace(old, new, 1)

old = """            r_ReadPixels(0, 0, vp[2], vp[3], GL_RGBA, GL_UNSIGNED_BYTE, NULL);"""
new = """            r_ReadPixels(0, 0, tw, th, GL_RGBA, GL_UNSIGNED_BYTE, NULL);"""
assert old in s
s = s.replace(old, new, 1)

open(p, "w", encoding="utf-8").write(s)
print("ok")
