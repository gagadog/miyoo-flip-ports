#!/usr/bin/env python3
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "rtprobe" in s:
    print("already patched"); raise SystemExit

old = """static int is_scene_rt(GLuint fb)
{
    if (!fb || !r_GetFbAttachment || !r_GetTexLevelParameteriv || !g_win_w || !g_win_h) return 0;
    GLint type = 0, name = 0, w = 0, h = 0;
    r_GetFbAttachment(GL_DRAW_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_FRAMEBUFFER_ATTACHMENT_OBJECT_TYPE, &type);
    if (type != 0x1702 /* GL_TEXTURE */) { drain_errors(); return 0; }
    r_GetFbAttachment(GL_DRAW_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_FRAMEBUFFER_ATTACHMENT_OBJECT_NAME, &name);
    r_GetTexLevelParameteriv(0x0DE1 /* GL_TEXTURE_2D */, 0, 0x1000 /* WIDTH */, &w);
    r_GetTexLevelParameteriv(0x0DE1, 0, 0x1001 /* HEIGHT */, &h);
    drain_errors();
    if (w != g_win_w || h != g_win_h) return 0;
    g_rt_tex = (GLuint)name;
    return 1;
}"""
new = """static int is_scene_rt(GLuint fb)
{
    if (!fb || !r_GetFbAttachment || !r_GetTexLevelParameteriv) return 0;
    GLint type = 0, name = 0, w = 0, h = 0;
    r_GetFbAttachment(GL_DRAW_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_FRAMEBUFFER_ATTACHMENT_OBJECT_TYPE, &type);
    if (type == 0x1702 /* GL_TEXTURE */) {
        r_GetFbAttachment(GL_DRAW_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_FRAMEBUFFER_ATTACHMENT_OBJECT_NAME, &name);
        r_GetTexLevelParameteriv(0x0DE1 /* GL_TEXTURE_2D */, 0, 0x1000 /* WIDTH */, &w);
        r_GetTexLevelParameteriv(0x0DE1, 0, 0x1001 /* HEIGHT */, &h);
    }
    drain_errors();
    static int probes;
    if (getenv("UA_GL_RTREDIRECT_LOG") && probes < 12) {
        probes++;
        fprintf(stderr, "[rtprobe] framebuffer %u: attachment type %d name %d %dx%d, window %dx%d\\n", fb, type, name, w, h,
                g_win_w, g_win_h);
    }
    if (type != 0x1702 || !w || !h) return 0;
    if (!g_win_w || !g_win_h) { g_win_w = w; g_win_h = h; }   // no window viewport seen: take the first one
    if (w != g_win_w || h != g_win_h) return 0;
    g_rt_tex = (GLuint)name;
    return name != 0;
}"""
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8").write(s)
print("ok")
