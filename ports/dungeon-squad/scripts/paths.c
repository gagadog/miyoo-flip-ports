#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdarg.h>
#include <stdio.h>
#include <string.h>
#include <fcntl.h>
#include <errno.h>
#include <unistd.h>

static int (*r_open)(const char *, int, ...);
static int (*r_open64)(const char *, int, ...);
static int (*r_openat)(int, const char *, int, ...);
static int (*r_openat64)(int, const char *, int, ...);
static FILE *(*r_fopen)(const char *, const char *);
static FILE *(*r_fopen64)(const char *, const char *);

static int interesting(const char *p)
{
    if (!p) return 0;
    return strstr(p, ".bundle") || strstr(p, "jar:file") ||
           strstr(p, "/aa/") || strstr(p, "android_asset") ||
           strstr(p, "base.apk") || strstr(p, "game.apk");
}

static void note(const char *fn, const char *p, long rc, int err)
{
    if (!interesting(p)) return;
    char buf[900];
    int n = snprintf(buf, sizeof buf, "[paths] %s(%s) -> %ld errno=%d\n", fn, p, rc, err);
    if (n > 0) write(2, buf, (size_t)n);
}

static void init(void)
{
    if (!r_open) r_open = dlsym(RTLD_NEXT, "open");
    if (!r_open64) r_open64 = dlsym(RTLD_NEXT, "open64");
    if (!r_openat) r_openat = dlsym(RTLD_NEXT, "openat");
    if (!r_openat64) r_openat64 = dlsym(RTLD_NEXT, "openat64");
    if (!r_fopen) r_fopen = dlsym(RTLD_NEXT, "fopen");
    if (!r_fopen64) r_fopen64 = dlsym(RTLD_NEXT, "fopen64");
}

int open(const char *p, int flags, ...)
{
    va_list ap; va_start(ap, flags); int mode = va_arg(ap, int); va_end(ap);
    init();
    int rc = r_open(p, flags, mode);
    note("open", p, rc, rc < 0 ? errno : 0);
    return rc;
}

int open64(const char *p, int flags, ...)
{
    va_list ap; va_start(ap, flags); int mode = va_arg(ap, int); va_end(ap);
    init();
    int rc = r_open64(p, flags, mode);
    note("open64", p, rc, rc < 0 ? errno : 0);
    return rc;
}

int openat(int d, const char *p, int flags, ...)
{
    va_list ap; va_start(ap, flags); int mode = va_arg(ap, int); va_end(ap);
    init();
    int rc = r_openat(d, p, flags, mode);
    note("openat", p, rc, rc < 0 ? errno : 0);
    return rc;
}

int openat64(int d, const char *p, int flags, ...)
{
    va_list ap; va_start(ap, flags); int mode = va_arg(ap, int); va_end(ap);
    init();
    int rc = r_openat64(d, p, flags, mode);
    note("openat64", p, rc, rc < 0 ? errno : 0);
    return rc;
}

FILE *fopen(const char *p, const char *m)
{
    init();
    FILE *rc = r_fopen(p, m);
    note("fopen", p, (long)rc, rc ? 0 : errno);
    return rc;
}

FILE *fopen64(const char *p, const char *m)
{
    init();
    FILE *rc = r_fopen64(p, m);
    note("fopen64", p, (long)rc, rc ? 0 : errno);
    return rc;
}
