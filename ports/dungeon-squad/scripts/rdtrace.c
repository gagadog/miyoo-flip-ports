#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdarg.h>
#include <stdio.h>
#include <string.h>
#include <fcntl.h>
#include <errno.h>
#include <unistd.h>
#include <sys/types.h>

static ssize_t (*r_read)(int, void *, size_t);
static ssize_t (*r_pread)(int, void *, size_t, off_t);
static ssize_t (*r_pread64)(int, void *, size_t, off64_t);

static int is_bundle(int fd)
{
    char link[64], path[512];
    snprintf(link, sizeof link, "/proc/self/fd/%d", fd);
    ssize_t n = readlink(link, path, sizeof path - 1);
    if (n <= 0) return 0;
    path[n] = 0;
    return strstr(path, ".bundle") != NULL;
}

static void note(const char *fn, int fd, ssize_t rc, long long off)
{
    if (!is_bundle(fd)) return;
    char buf[256];
    int n = snprintf(buf, sizeof buf, "[rd] %s(fd=%d off=%lld) -> %ld errno=%d\n",
                     fn, fd, off, (long)rc, rc < 0 ? errno : 0);
    if (n > 0) write(2, buf, (size_t)n);
}

ssize_t read(int fd, void *b, size_t n)
{
    if (!r_read) r_read = dlsym(RTLD_NEXT, "read");
    ssize_t rc = r_read(fd, b, n);
    note("read", fd, rc, -1);
    return rc;
}

ssize_t pread(int fd, void *b, size_t n, off_t off)
{
    if (!r_pread) r_pread = dlsym(RTLD_NEXT, "pread");
    ssize_t rc = r_pread(fd, b, n, off);
    note("pread", fd, rc, (long long)off);
    return rc;
}

ssize_t pread64(int fd, void *b, size_t n, off64_t off)
{
    if (!r_pread64) r_pread64 = dlsym(RTLD_NEXT, "pread64");
    ssize_t rc = r_pread64(fd, b, n, off);
    note("pread64", fd, rc, (long long)off);
    return rc;
}
