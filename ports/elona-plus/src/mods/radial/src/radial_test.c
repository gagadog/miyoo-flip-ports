/* Minimal native plugin test: draw an overlay rectangle/text every frame. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <unistd.h>

static void (*ov_begin)(void);
static void (*ov_rect)(float, float, float, float, int, int, int, int);
static void (*ov_text)(float, float, const char *, int, int, int, int, int);
static void (*ov_end)(void);

static void logmsg(const char *s)
{
    (void)!write(2, s, __builtin_strlen(s));
}

__attribute__((constructor)) static void ctor(void)
{
    logmsg("[radial] plugin loaded\n");
}

int elona_native_init(void)
{
    void *h = dlopen("libmain.so", RTLD_NOW | RTLD_NOLOAD);
    int n = 0;
    if (!h) {
        logmsg("[radial] libmain not loaded\n");
        return 0;
    }
    ov_begin = dlsym(h, "elona_overlay_begin");
    ov_rect = dlsym(h, "elona_overlay_rect");
    ov_text = dlsym(h, "elona_overlay_text");
    ov_end = dlsym(h, "elona_overlay_end");
    if (ov_begin) n++;
    if (ov_rect) n++;
    if (ov_text) n++;
    if (ov_end) n++;
    {
        char b[96];
        int k = snprintf(b, sizeof(b), "[radial] init symbols=%d\n", n);
        if (k > 0) (void)!write(2, b, (size_t)k);
    }
    return n;
}

void elona_native_tick(void)
{
}

void elona_native_render(void *renderer)
{
    (void)renderer;
    static int once = 0;
    if (!ov_begin || !ov_rect || !ov_text || !ov_end) return;
    if (!once) {
        once = 1;
        logmsg("[radial] first render\n");
    }
    ov_begin();
    ov_rect(40, 40, 220, 120, 200, 30, 30, 220);
    ov_text(60, 60, "RADIAL TEST 干涉", 24, 255, 255, 255, 255);
    ov_rect(40, 180, 220, 40, 30, 30, 30, 220);
    ov_text(60, 185, "L1 + 方向键", 20, 255, 220, 120, 255);
    ov_end();
}
