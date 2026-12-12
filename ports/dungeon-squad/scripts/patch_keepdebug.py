#!/usr/bin/env python3
"""UA_GL_KEEPDEBUG=1: log every drain (framebuffer and the pixel read)."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "UA_GL_KEEPDEBUG" in s:
    print("already patched"); raise SystemExit
old = """    r_ReadPixels(vp[0] + vp[2] / 2, vp[1] + vp[3] / 2, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, px);
    r_ReadPixels(vp[0] + vp[2] / 4, vp[1] + vp[3] / 4, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, px);
    drain_errors();"""
new = """    r_ReadPixels(vp[0] + vp[2] / 2, vp[1] + vp[3] / 2, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, px);
    unsigned char px2[4] = { 0, 0, 0, 0 };
    r_ReadPixels(vp[0] + vp[2] / 4, vp[1] + vp[3] / 4, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, px2);
    if (getenv("UA_GL_KEEPDEBUG"))
        fprintf(stderr, "[keep] fb%u %dx%d+%d+%d centre (%d,%d,%d,%d) quarter (%d,%d,%d,%d)\\n", fb,
                vp[2], vp[3], vp[0], vp[1], px[0], px[1], px[2], px[3], px2[0], px2[1], px2[2], px2[3]);
    drain_errors();"""
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8").write(s)
print("ok")
