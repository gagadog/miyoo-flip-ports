#!/usr/bin/env python3
"""UA_GL_SWAPREAD=1: read the whole window back right before SDL_GL_SwapWindow, so the driver has
written the frame to memory before the buffer is flipped to the display."""
p = "/home/wang/portmaster-unity/runtime/host/display_sdl.c"
s = open(p, encoding="utf-8").read()
if "UA_GL_SWAPREAD" in s:
    print("already patched"); raise SystemExit

old = """static int sdl_swap(void *user)
{
    (void)user;
    if (g_pt) return glpresent_swap();
    if (SDL_GL_GetCurrentWindow() != g_win) return -1;      // not made current through SDL here
    SDL_GL_SwapWindow(g_win);
    return 0;
}"""
new = """static int swap_read_on(void)
{
    static int on = -1;
    if (on < 0) { const char *e = getenv("UA_GL_SWAPREAD"); on = e && *e && *e != '0' ? 1 : 0; }
    return on;
}

// the frame's pixels into memory before the flip: Mali's blob otherwise leaves the tiles in its tile
// buffer and the display scans out what was in the buffer before
static void swap_read(void)
{
    typedef void (*readpix_t)(int, int, int, int, unsigned, unsigned, void *);
    typedef void (*getiv_t)(unsigned, int *);
    static readpix_t rp;
    static getiv_t giv;
    if (!rp) {
        rp = (readpix_t)SDL_GL_GetProcAddress("glReadPixels");
        giv = (getiv_t)SDL_GL_GetProcAddress("glGetIntegerv");
    }
    if (!rp || !giv) return;
    int vp[4] = { 0, 0, 1, 1 };
    giv(0x0BA2 /* GL_VIEWPORT */, vp);
    if (vp[2] <= 0 || vp[3] <= 0) return;
    long need = (long)vp[2] * vp[3] * 4;
    static unsigned char *buf;
    static long cap;
    if (need > cap) { free(buf); buf = malloc(need); cap = buf ? need : 0; }
    if (!buf) return;
    rp(0, 0, vp[2], vp[3], 0x1908 /* RGBA */, 0x1401 /* UNSIGNED_BYTE */, buf);
}

static int sdl_swap(void *user)
{
    (void)user;
    if (g_pt) return glpresent_swap();
    if (SDL_GL_GetCurrentWindow() != g_win) return -1;      // not made current through SDL here
    if (swap_read_on()) swap_read();
    SDL_GL_SwapWindow(g_win);
    return 0;
}"""
assert old in s
s = s.replace(old, new, 1)
if "#include <stdlib.h>" not in s:
    s = s.replace("#include <stdio.h>", "#include <stdio.h>\n#include <stdlib.h>", 1)
open(p, "w", encoding="utf-8").write(s)
print("ok")
