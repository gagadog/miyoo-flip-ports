#!/usr/bin/env python3
"""full mode: allocate the pixel-pack buffer once, not at every drain."""
p = "/home/wang/portmaster-unity/runtime/host/gltrace.c"
s = open(p, encoding="utf-8").read()
if "g_full_pbo" in s:
    print("already patched"); raise SystemExit
old = """        if (r_GenBuffers && r_BufferData && r_BindBuffer) {
            if (!pbo_id) r_GenBuffers(1, &pbo_id);
            r_BindBuffer(GL_PIXEL_PACK_BUFFER, pbo_id);
            r_BufferData(GL_PIXEL_PACK_BUFFER, (long long)vp[2] * vp[3] * 4, NULL, 0x88E8 /* STREAM_READ */);
            r_ReadPixels(0, 0, vp[2], vp[3], GL_RGBA, GL_UNSIGNED_BYTE, NULL);"""
new = """        if (r_GenBuffers && r_BufferData && r_BindBuffer) {
            static long long pbo_size;
            long long want = (long long)vp[2] * vp[3] * 4;
            if (!pbo_id) r_GenBuffers(1, &pbo_id);
            r_BindBuffer(GL_PIXEL_PACK_BUFFER, pbo_id);
            if (want > pbo_size) { pbo_size = want; r_BufferData(GL_PIXEL_PACK_BUFFER, pbo_size, NULL, 0x88E8 /* STREAM_READ */); }
            r_ReadPixels(0, 0, vp[2], vp[3], GL_RGBA, GL_UNSIGNED_BYTE, NULL);"""
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8").write(s)
print("ok")
