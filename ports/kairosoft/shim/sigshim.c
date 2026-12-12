/* LD_PRELOAD shim for ua_host64's fake JNI lookups.
 *
 * 1) Method signatures: Unity/Kairosoft asks for generic Object returns
 *    (Class.forName(String)Object, Locale.getDefault()Object, ...), while
 *    ua_host registers concrete class returns.  Compare only the parameter
 *    part: Java has no return-type overloading, and every reference return
 *    is a jobject anyway.
 *
 * 2) Field types: the game reads UnityPlayer.currentActivity with the type
 *    Object while ua_host registers it as Landroid/app/Activity;.  Field
 *    names are unique in a Java class, so any two reference types can be
 *    treated as the same for the field lookup.
 */
#define _GNU_SOURCE
#include <string.h>
#include <dlfcn.h>
#include <stddef.h>

static int (*real_strcmp)(const char *, const char *);

static int fallback(const char *a, const char *b)
{
    while (*a && *a == *b) { a++; b++; }
    return (unsigned char)*a - (unsigned char)*b;
}

static int same_params(const char *a, const char *b)
{
    if (*a != '(' || *b != '(') return 0;
    const char *pa = strchr(a, ')');
    const char *pb = strchr(b, ')');
    if (!pa || !pb) return 0;
    size_t na = (size_t)(pa - a) + 1;
    size_t nb = (size_t)(pb - b) + 1;
    return na == nb && memcmp(a, b, na) == 0;
}

static int ref_type(const char *s)
{
    size_t n = strlen(s);
    return n >= 2 && s[0] == 'L' && s[n - 1] == ';';
}

__attribute__((constructor)) static void init(void)
{
    real_strcmp = (int (*)(const char *, const char *))dlsym(RTLD_NEXT, "strcmp");
}

int strcmp(const char *a, const char *b)
{
    if (a && b) {
        if (same_params(a, b)) return 0;
        if (ref_type(a) && ref_type(b)) return 0;
    }
    return real_strcmp ? real_strcmp(a, b) : fallback(a, b);
}
