#define _GNU_SOURCE
#include <dlfcn.h>
#include <stddef.h>
#include <unistd.h>
#include <stdio.h>

static void (*real_swap)(void *);
static void (*gl_read)(int, int, int, int, unsigned, unsigned, void *);
static void (*gl_finish)(void);
static int inited;
static int logged;

void SDL_GL_SwapWindow(void *win)
{
    if (!real_swap)
        real_swap = (void (*)(void *))dlsym(RTLD_NEXT, "SDL_GL_SwapWindow");
    if (!inited) {
        gl_read = (void (*)(int, int, int, int, unsigned, unsigned, void *))
            dlsym(RTLD_DEFAULT, "glReadPixels");
        gl_finish = (void (*)(void))dlsym(RTLD_DEFAULT, "glFinish");
        inited = 1;
    }
    if (!logged) {
        char buf[128];
        int n = snprintf(buf, sizeof buf, "swapsync: read=%p finish=%p\n",
                         (void *)gl_read, (void *)gl_finish);
        if (n > 0) write(2, buf, (size_t)n);
        logged = 1;
    }
    if (gl_finish)
        gl_finish();
    else if (gl_read) {
        unsigned char px[4];
        gl_read(0, 0, 1, 1, 0x1908, 0x1401, px);
    }
    if (real_swap)
        real_swap(win);
}
