/* LD_PRELOAD hooks for exported platform:: functions in libmain.so */
#define _GNU_SOURCE
#include <stdio.h>
#include <unistd.h>
#include <stdlib.h>
#include <dlfcn.h>

static void logmsg(const char *s) {
    (void)!write(2, s, __builtin_strlen(s));
}

int hook_need_export(void) __asm__("_ZN8platform18assets_need_exportEv");
int hook_need_export(void) {
    logmsg("[hook] assets_need_export -> false\n");
    return 0;
}

int hook_export_assets(void) __asm__("_ZN8platform13export_assetsEv");
int hook_export_assets(void) {
    logmsg("[hook] export_assets -> true\n");
    return 1;
}

void hook_splash_show(void) __asm__("_ZN8platform11splash_showERKNSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEES8_");
void hook_splash_show(void) {
    logmsg("[hook] splash_show (skipped)\n");
}

void hook_splash_close(void) __asm__("_ZN8platform12splash_closeEv");
void hook_splash_close(void) {
    logmsg("[hook] splash_close\n");
}

void hook_splash_pump(void) __asm__("_ZN8platform11splash_pumpEv");
void hook_splash_pump(void) {
}

/* experiment: let the game lay out at 800x600 when ELONA_MODE=800 */
int hook_window_init(const void *title, int w, int h)
    __asm__("_ZN8platform11window_initERKNSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEEii");
int hook_window_init(const void *title, int w, int h) {
    typedef int (*fn_t)(const void *, int, int);
    static fn_t real;
    if (!real) real = (fn_t)dlsym(RTLD_NEXT, "_ZN8platform11window_initERKNSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEEii");
    const char *mode = getenv("ELONA_MODE");
    int nw = w, nh = h;
    if (mode && atoi(mode) >= 800) { nw = 800; nh = 600; }
    if (!real) { logmsg("[hook] window_init: real not found\n"); return 0; }
    int r = real(title, nw, nh);
    {
        char buf[80];
        int n = snprintf(buf, sizeof(buf), "[hook] window_init(%d,%d)->(%d,%d) = %d\n", w, h, nw, nh, r);
        if (n > 0) (void)!write(2, buf, (size_t)n);
    }
    return r;
}
