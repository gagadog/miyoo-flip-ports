#!/usr/bin/env python3
"""UA_GL_NOMAPSYNC=1: glMapBufferRange loses GL_MAP_UNSYNCHRONIZED_BIT, so the driver never hands the
game a buffer region the GPU may still be reading (Unity's dynamic geometry is a ring buffer)."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "UA_GL_NOMAPSYNC" in s:
    print("already patched"); raise SystemExit

old = """static int g_keep, g_noinval, g_fix;   // UA_GL_KEEPREAD, UA_GL_NOINVAL, UA_GL_KEEPFIX"""
new = """static int g_keep, g_noinval, g_fix;   // UA_GL_KEEPREAD, UA_GL_NOINVAL, UA_GL_KEEPFIX
static int g_nomapsync;                // UA_GL_NOMAPSYNC"""
assert old in s
s = s.replace(old, new, 1)

old = """static void *w_MapBufferRange(GLenum t, GLintptr o, GLsizeiptr l, GLbitfield a)
{ if (ON) { g_buf_bytes += l; log_upload("MapBufferRange", t, (long)o, (long)l, (long)a); } return r_MapBufferRange(t, o, l, a); }"""
new = """static void *w_MapBufferRange(GLenum t, GLintptr o, GLsizeiptr l, GLbitfield a)
{
    if (g_nomapsync) a &= ~(GLbitfield)0x0020;      // GL_MAP_UNSYNCHRONIZED_BIT: the GPU may still read it
    if (ON) { g_buf_bytes += l; log_upload("MapBufferRange", t, (long)o, (long)l, (long)a); }
    return r_MapBufferRange(t, o, l, a);
}"""
assert old in s, "MapBufferRange wrapper not found"
s = s.replace(old, new, 1)

old = """    if (g_every > 0 || g_keep || g_noinval) {"""
new = """    const char *nms = getenv("UA_GL_NOMAPSYNC");
    g_nomapsync = nms && *nms && *nms != '0';
    if (g_every > 0 || g_keep || g_noinval || g_nomapsync) {"""
assert old in s
s = s.replace(old, new, 1)

old = """            fprintf(stderr, "[gl] keepread %d fix %d noinval %d (%d entry points)\\n", g_keep, g_fix, g_noinval, k);"""
new = """            fprintf(stderr, "[gl] keepread %d fix %d noinval %d nomapsync %d (%d entry points)\\n", g_keep, g_fix, g_noinval, g_nomapsync, k);"""
assert old in s
s = s.replace(old, new, 1)

open(p, "w", encoding="utf-8").write(s)
print("ok")
