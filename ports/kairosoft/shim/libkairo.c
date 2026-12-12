/*
 * libkairo.so - JNI shim for Kairosoft's Java plugin classes on ua_host64.
 *
 * The Unity Android player host implements Unity's Android JNI surface but
 * not the game's own kairo.android.plugin.* classes.  The C# KairoLibrary
 * calls those at startup (DisplayMetrics, GLES20, package name, ...), so the
 * game throws and quits on a black screen.  This library registers native
 * implementations of the small subset the game actually uses.
 *
 * Built freestanding (no libc), loaded by libmain's JNI_OnLoad trampoline.
 */
#include <jni.h>
#include <dlfcn.h>
#include <pthread.h>
#include <unistd.h>
#include <dirent.h>
#include <fcntl.h>
#include <sys/stat.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>

#define STB_TRUETYPE_IMPLEMENTATION
#include "stb_truetype.h"
#define STB_IMAGE_WRITE_IMPLEMENTATION
#include "stb_image_write.h"

extern char *getenv(const char *);
extern int mkdir(const char *, unsigned int);
extern int unlink(const char *);
extern long lseek(int, long, int);

extern long write(int, const void *, unsigned long);
extern int snprintf(char *, unsigned long, const char *, ...);

#define KLOG(s) write(2, s, sizeof(s) - 1)

/* ---- managed stack walk: libil2cpp's addresses are file vaddrs + module base ---- */
extern int open(const char *, int, ...);
extern long read(int, void *, unsigned long);
extern int close(int);

static unsigned long il2cpp_base(void)
{
    static char mbuf[131072];
    int fd = open("/proc/self/maps", 0);
    if (fd < 0) return 0;
    long n = 0;
    while (n < (long)sizeof mbuf - 1) {
        long r = read(fd, mbuf + n, sizeof mbuf - 1 - (unsigned long)n);
        if (r <= 0) break;
        n += r;
    }
    close(fd);
    if (n <= 0) return 0;
    mbuf[n] = 0;
    {
        char tb[96];
        int tk = snprintf(tb, sizeof tb, "stack: maps %ld bytes\n", n);
        if (tk > 0) write(2, tb, (unsigned long)tk);
    }
    char *p = mbuf;
    while (p && *p) {
        char *nl = 0;
        for (char *q = p; *q; q++) if (*q == '\n') { nl = q; break; }
        if (nl) *nl = 0;
        int hit = 0;
        const char *needle = "libil2cpp.so";
        for (char *q = p; *q; q++) {
            int k = 0;
            while (needle[k] && q[k] == needle[k]) k++;
            if (!needle[k]) { hit = 1; break; }
        }
        if (hit) {
            unsigned long a = 0, off = 0;
            int i = 0;
            char c;
            for (; p[i] && p[i] != '-'; i++) {
                c = p[i];
                int v = (c >= '0' && c <= '9') ? c - '0' : (c >= 'a' && c <= 'f') ? c - 'a' + 10 : (c >= 'A' && c <= 'F') ? c - 'A' + 10 : -1;
                if (v < 0) break;
                a = (a << 4) | (unsigned long)v;
            }
            while (p[i] && p[i] != ' ') i++;
            while (p[i] == ' ') i++;
            while (p[i] && p[i] != ' ') i++;      /* perms */
            while (p[i] == ' ') i++;
            for (; p[i] && p[i] != ' '; i++) {   /* offset */
                c = p[i];
                int v = (c >= '0' && c <= '9') ? c - '0' : (c >= 'a' && c <= 'f') ? c - 'a' + 10 : (c >= 'A' && c <= 'F') ? c - 'A' + 10 : -1;
                if (v < 0) break;
                off = (off << 4) | (unsigned long)v;
            }
            {
                char tb[512];
                int tk = snprintf(tb, sizeof tb, "stack: map %lx..%lx off %lx : %s\n", a,
                                  (unsigned long)0, off, p);
                if (tk > 0) write(2, tb, (unsigned long)(tk > (int)sizeof tb - 1 ? sizeof tb - 1 : tk));
            }
            return a - off;
        }
        p = nl ? nl + 1 : 0;
    }
    return 0;
}

typedef struct { const void *method; unsigned long ip; } KFrame;

static void dump_cs_stack(const char *tag)
{
    unsigned long base = il2cpp_base();
    char b[256];
    if (!base) { KLOG("stack: no libil2cpp base\n"); return; }
    if (*(const unsigned int *)base != 0x464C457Fu) { KLOG("stack: base is not ELF\n"); return; }
    unsigned long sp = (unsigned long)__builtin_frame_address(0);
    unsigned long fsize = 0x2000000UL;
    int k = snprintf(b, sizeof b, "raw stack rvas at %s (sp %lx):\n", tag, sp);
    if (k > 0) write(2, b, (unsigned long)k);
    int shown = 0;
    for (int i = 1; i < 8192 && shown < 120; i++) {
        unsigned long v = ((volatile unsigned long *)sp)[i];
        if (v < base || v >= base + fsize) continue;
        unsigned long rva = v - base;
        if (rva < 0x1000) continue;
        k = snprintf(b, sizeof b, "  s%04d rva=%lx\n", i, rva);
        if (k > 0) write(2, b, (unsigned long)k);
        shown++;
    }
    KLOG("raw stack end\n");
}


static jint JNICALL u_getAppWidth(JNIEnv *e, jclass c)  { (void)e; (void)c; return 640; }
static jint JNICALL u_getAppHeight(JNIEnv *e, jclass c) { (void)e; (void)c; return 480; }
static jint JNICALL u_getWidth(JNIEnv *e, jclass c)     { (void)e; (void)c; return 640; }
static jint JNICALL u_getHeight(JNIEnv *e, jclass c)    { (void)e; (void)c; return 480; }
static jint JNICALL u_getStatusBarHeight(JNIEnv *e, jclass c) { (void)e; (void)c; return 0; }
static jint JNICALL u_getSystemBarHeight(JNIEnv *e, jclass c) { (void)e; (void)c; return 0; }

static jfloat JNICALL u_getScaleRatio4(JNIEnv *e, jclass c, jint w, jint h, jint px, jint py)
{
    (void)e; (void)c;
    if (w <= 0 || h <= 0) return 200.0f;
    /* min((screenW+px)*100/w, (screenH+py)*100/h), as kairo.android.plugin.Utility does */
    {
        float a = ((640.0f + (float)px) * 100.0f) / (float)w;
        float b = ((480.0f + (float)py) * 100.0f) / (float)h;
        return a < b ? a : b;
    }
}
static jfloat JNICALL u_getScaleRatio2(JNIEnv *e, jclass c, jint w, jint h)
{
    return u_getScaleRatio4(e, c, w, h, 0, 0);
}

static jint JNICALL u_getLanguage(JNIEnv *e, jclass c, jobject ctx) { (void)e; (void)c; (void)ctx; return 0; }
static jlong JNICALL u_getClockTime(JNIEnv *e, jclass c) { (void)e; (void)c; return 0; }
static jint JNICALL u_getLicense(JNIEnv *e, jclass c) { (void)e; (void)c; return 0; }
static jboolean JNICALL u_false(JNIEnv *e, jclass c) { (void)e; (void)c; return JNI_FALSE; }

static jstring JNICALL u_pkg(JNIEnv *e, jclass c)
{
    (void)c;
    return (*e)->NewStringUTF(e, "net.kairosoft.android.bouken2");
}
static jstring JNICALL u_empty(JNIEnv *e, jclass c)
{
    (void)c;
    return (*e)->NewStringUTF(e, "");
}
static const char *prefs_dir(void)
{
    static char buf[512];
    static int done;
    if (!done) {
        const char *base = getenv("UA_DATA_DIR");
        if (!base || !*base) base = "/mnt/sdcard/App/DungeonVillage2/arm64/data";
        snprintf(buf, sizeof buf, "%s/files/prefs", base);
        mkdir(buf, 0755);
        done = 1;
    }
    return buf;
}

static int hexv(int c)
{
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

static int enc_key(const char *k, char *out, int cap)
{
    static const char hx[] = "0123456789ABCDEF";
    int n = 0;
    for (; *k; k++) {
        unsigned char c = (unsigned char)*k;
        int plain = (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') ||
                    (c >= '0' && c <= '9') || c == '-' || c == '_' || c == '.';
        if (plain) {
            if (n < cap - 1) out[n++] = (char)c;
        } else {
            if (n < cap - 3) {
                out[n++] = '%';
                out[n++] = hx[c >> 4];
                out[n++] = hx[c & 15];
            }
        }
    }
    out[n] = 0;
    return n;
}

static int dec_key(const char *nm, char *out, int cap)
{
    int n = 0;
    while (*nm) {
        if (nm[0] == '%' && hexv(nm[1]) >= 0 && hexv(nm[2]) >= 0) {
            if (n < cap - 1) out[n++] = (char)((hexv(nm[1]) << 4) | hexv(nm[2]));
            nm += 3;
        } else {
            if (n < cap - 1) out[n++] = *nm;
            nm++;
        }
    }
    out[n] = 0;
    return n;
}

static void pref_path(char *out, int cap, const char *key)
{
    char enc[512];
    enc_key(key, enc, (int)sizeof enc);
    snprintf(out, cap, "%s/%s", prefs_dir(), enc);
}

static jstring JNICALL u_prefkeys(JNIEnv *e, jclass c)
{
    (void)c;
    /* Kairosoft's Java StringUtil.getString(String[]) format: "k1","k2" */
    static char out[8192];
    int n = 0;
    DIR *d = opendir(prefs_dir());
    out[0] = 0;
    if (d) {
        struct dirent *de;
        while ((de = readdir(d))) {
            const char *nm = de->d_name;
            if (nm[0] == '.') continue;
            char key[512];
            int kl = dec_key(nm, key, (int)sizeof key);
            if (kl <= 0) continue;
            if (n && n < (int)sizeof out - 1) out[n++] = ',';
            if (n < (int)sizeof out - 1) out[n++] = '"';
            for (int i = 0; i < kl && n < (int)sizeof out - 2; i++) {
                char ch = key[i];
                if (ch == ',' || ch == '&' || ch == '@' || ch == '\\') {
                    if (n < (int)sizeof out - 2) out[n++] = '\\';
                }
                if (n < (int)sizeof out - 2) out[n++] = ch;
            }
            if (n < (int)sizeof out - 1) out[n++] = '"';
        }
        closedir(d);
    }
    out[n] = 0;
    if (n == 0) {
        /* the C# parser expects at least one quoted key; a '9' key matches no
           record type and is ignored by RecordStore, but keeps the parser happy */
        out[0] = '"'; out[1] = '9'; out[2] = '"'; out[3] = 0;
    }
    return (*e)->NewStringUTF(e, out);
}

static jbyteArray JNICALL u_getPref(JNIEnv *e, jclass c, jstring key)
{
    (void)c;
    char path[600];
    if (!key) return (*e)->NewByteArray(e, 0);
    const char *k = (*e)->GetStringUTFChars(e, key, 0);
    if (!k) return (*e)->NewByteArray(e, 0);
    pref_path(path, sizeof path, k);
    (*e)->ReleaseStringUTFChars(e, key, k);
    int fd = open(path, 0);
    if (fd < 0) return (*e)->NewByteArray(e, 0);
    long sz = lseek(fd, 0, 2);
    if (sz < 0) sz = 0;
    lseek(fd, 0, 0);
    jbyteArray arr = (*e)->NewByteArray(e, (jsize)sz);
    if (arr && sz > 0) {
        jbyte *buf = (*e)->GetByteArrayElements(e, arr, 0);
        if (buf) {
            long got = 0;
            while (got < sz) {
                long r = read(fd, buf + got, (unsigned long)(sz - got));
                if (r <= 0) break;
                got += r;
            }
            (*e)->ReleaseByteArrayElements(e, arr, buf, 0);
        }
    }
    close(fd);
    return arr;
}

static void JNICALL u_putPref(JNIEnv *e, jclass c, jstring key, jbyteArray data)
{
    (void)c;
    if (!key) return;
    const char *k = (*e)->GetStringUTFChars(e, key, 0);
    if (!k) return;
    char path[600];
    pref_path(path, sizeof path, k);
    (*e)->ReleaseStringUTFChars(e, key, k);
    if (!data) { unlink(path); return; }
    jsize sz = (*e)->GetArrayLength(e, data);
    int fd = open(path, 1 | 64 | 512, 0644);   /* O_WRONLY|O_CREAT|O_TRUNC */
    if (fd < 0) return;
    if (sz > 0) {
        jbyte *buf = (*e)->GetByteArrayElements(e, data, 0);
        if (buf) {
            long put = 0;
            while (put < sz) {
                long r = write(fd, buf + put, (unsigned long)(sz - put));
                if (r <= 0) break;
                put += r;
            }
            (*e)->ReleaseByteArrayElements(e, data, buf, 1);   /* JNI_ABORT: no changes */
        }
    }
    close(fd);
}

static void JNICALL u_removePref(JNIEnv *e, jclass c, jstring key)
{
    (void)c;
    if (!key) return;
    const char *k = (*e)->GetStringUTFChars(e, key, 0);
    if (!k) return;
    char path[600];
    pref_path(path, sizeof path, k);
    unlink(path);
    (*e)->ReleaseStringUTFChars(e, key, k);
}

static jboolean JNICALL u_existPref(JNIEnv *e, jclass c, jstring key)
{
    (void)c;
    if (!key) return JNI_FALSE;
    const char *k = (*e)->GetStringUTFChars(e, key, 0);
    if (!k) return JNI_FALSE;
    char path[600];
    pref_path(path, sizeof path, k);
    (*e)->ReleaseStringUTFChars(e, key, k);
    int fd = open(path, 0);
    if (fd >= 0) { close(fd); return JNI_TRUE; }
    return JNI_FALSE;
}
static jstring JNICALL u_tz(JNIEnv *e, jclass c)
{
    (void)c;
    return (*e)->NewStringUTF(e, "Asia/Tokyo");
}
static jstring JNICALL u_adid(JNIEnv *e, jclass c)
{
    (void)c;
    return (*e)->NewStringUTF(e, "");
}
static jboolean JNICALL u_hasPermission(JNIEnv *e, jclass c, jstring s)
{
    (void)e; (void)c; (void)s;
    return JNI_TRUE;
}
static jboolean JNICALL u_handleBonus(JNIEnv *e, jclass c, jint a, jint b, jobject i)
{
    (void)e; (void)c; (void)a; (void)b; (void)i;
    return JNI_FALSE;
}
static jint JNICALL u_showDialog(JNIEnv *e, jclass c, jint icon, jstring title, jstring msg, jobject buttons)
{
    (void)c; (void)icon; (void)buttons;
    const char *t = title ? (*e)->GetStringUTFChars(e, title, 0) : 0;
    const char *m = msg ? (*e)->GetStringUTFChars(e, msg, 0) : 0;
    char b[900];
    int n = snprintf(b, sizeof b, "libkairo dialog: %s: %s\n", t ? t : "", m ? m : "");
    if (n > 0) write(2, b, (unsigned long)n);
    dump_cs_stack("dialog");
    if (title) (*e)->ReleaseStringUTFChars(e, title, t);
    if (msg) (*e)->ReleaseStringUTFChars(e, msg, m);
    return 0;
}
static jint JNICALL u_showDialog3(JNIEnv *e, jclass c, jint icon, jstring title, jstring msg)
{
    return u_showDialog(e, c, icon, title, msg, 0);
}
static jintArray JNICALL u_battery(JNIEnv *e, jclass c)
{
    (void)c;
    jintArray a = (*e)->NewIntArray(e, 2);
    if (a) {
        jint v[2] = { 100, 1 };
        (*e)->SetIntArrayRegion(e, a, 0, 2, v);
    }
    return a;
}
static jbyteArray JNICALL u_emptyBytes(JNIEnv *e, jclass c)
{
    (void)c;
    return (*e)->NewByteArray(e, 0);
}
static jobject JNICALL u_null(JNIEnv *e, jclass c)
{
    (void)e; (void)c;
    return 0;
}
static jobjectArray JNICALL u_emptyStrings(JNIEnv *e, jclass c)
{
    (void)c;
    jclass s = (*e)->FindClass(e, "java/lang/String");
    return (*e)->NewObjectArray(e, 0, s, 0);
}
static jint JNICALL u_zero(JNIEnv *e, jclass c)
{
    (void)e; (void)c;
    return 0;
}
static jboolean JNICALL u_true(JNIEnv *e, jclass c)
{
    (void)e; (void)c;
    return JNI_TRUE;
}

/* android.view.Display */
static void set_i(JNIEnv *e, jobject o, const char *n, jint v)
{
    jclass c = (*e)->GetObjectClass(e, o);
    if (!c) return;
    jfieldID f = (*e)->GetFieldID(e, c, n, "I");
    if (f) (*e)->SetIntField(e, o, f, v);
}
static void set_f(JNIEnv *e, jobject o, const char *n, jfloat v)
{
    jclass c = (*e)->GetObjectClass(e, o);
    if (!c) return;
    jfieldID f = (*e)->GetFieldID(e, c, n, "F");
    if (f) (*e)->SetFloatField(e, o, f, v);
}
static void JNICALL d_getMetrics(JNIEnv *e, jobject self, jobject dm)
{
    (void)self;
    if (!dm) return;
    set_i(e, dm, "widthPixels", 640);
    set_i(e, dm, "heightPixels", 480);
    set_i(e, dm, "densityDpi", 320);
    set_f(e, dm, "density", 2.0f);
    set_f(e, dm, "scaledDensity", 2.0f);
    set_f(e, dm, "xdpi", 320.0f);
    set_f(e, dm, "ydpi", 320.0f);
}
static void JNICALL d_getRealSize(JNIEnv *e, jobject self, jobject pt)
{
    (void)self;
    if (!pt) return;
    set_i(e, pt, "x", 640);
    set_i(e, pt, "y", 480);
}

/* android.opengl.GLES20 */
static jstring JNICALL gl_getString(JNIEnv *e, jclass c, jint name)
{
    (void)c; (void)name;
    {
        char lb[96];
        int bk = snprintf(lb, sizeof lb, "libkairo: il2cpp base %lx\n", il2cpp_base());
        if (bk > 0) write(2, lb, (unsigned long)bk);
    }
    jstring r = (*e)->NewStringUTF(e,
        "GL_OES_texture_npot GL_OES_vertex_array_object GL_OES_compressed_ETC1_RGB8_texture "
        "GL_EXT_texture_filter_anisotropic GL_EXT_texture_compression_astc_ldr "
        "GL_OES_depth24 GL_OES_depth_texture GL_OES_rgb8_rgba8 GL_EXT_texture_format_BGRA8888");
    KLOG("libkairo: glGetString called\n");
    return r;
}

static char g_input_text[256];

static void copy_jstr(JNIEnv *e, jstring s)
{
    g_input_text[0] = 0;
    if (!s) return;
    const char *p = (*e)->GetStringUTFChars(e, s, 0);
    if (!p) return;
    int n = 0;
    while (p[n] && n < (int)sizeof g_input_text - 1) { g_input_text[n] = p[n]; n++; }
    g_input_text[n] = 0;
    (*e)->ReleaseStringUTFChars(e, s, p);
}

static jstring JNICALL u_showInput(JNIEnv *e, jclass c, jstring title, jstring text, jint maxLen,
                                   jstring pos, jstring neg, jint mode)
{
    (void)c; (void)title; (void)maxLen; (void)pos; (void)neg; (void)mode;
    copy_jstr(e, text);
    KLOG("libkairo: showInputPanel (returns default text)\n");
    return (*e)->NewStringUTF(e, g_input_text);
}

static jstring JNICALL u_imeOnBlock(JNIEnv *e, jclass c, jstring text, jint a, jint b)
{
    (void)c; (void)a; (void)b;
    copy_jstr(e, text);
    return (*e)->NewStringUTF(e, g_input_text);
}

static void JNICALL u_startInput(JNIEnv *e, jclass c, jstring title, jstring text, jint maxLen,
                                 jstring pos, jstring neg, jint mode)
{
    (void)c; (void)title; (void)maxLen; (void)pos; (void)neg; (void)mode;
    copy_jstr(e, text);
}

static jboolean JNICALL u_inputDone(JNIEnv *e, jclass c) { (void)e; (void)c; return JNI_TRUE; }
static jstring JNICALL u_inputResult(JNIEnv *e, jclass c) { (void)c; return (*e)->NewStringUTF(e, g_input_text); }

/* ---- Chinese/Japanese UI font: render Utility.makeFontTexture as a PNG ----
 * The game calls the Java plugin to rasterise its dynamic font atlas.  The
 * host has no Android Paint/Typeface, so render the requested text with a
 * bundled CJK TrueType font (simhei.ttf) and return PNG bytes. */
static unsigned char *g_font_data;
static stbtt_fontinfo g_font;
static int g_font_state;

static void font_load(void)
{
    if (g_font_state) return;
    g_font_state = -1;
    static const char *paths[] = {
        "/mnt/sdcard/App/Mujin237/arm64/lib/simhei.ttf",
        "/mnt/sdcard/App/Mujin/arm64/lib/simhei.ttf",
        "/mnt/sdcard/App/DungeonVillage2/arm64/lib/simhei.ttf",
        0
    };
    for (int i = 0; paths[i]; i++) {
        int fd = open(paths[i], O_RDONLY);
        if (fd < 0) continue;
        struct stat st;
        if (fstat(fd, &st) == 0 && st.st_size > 0) {
            unsigned char *d = (unsigned char *)malloc((size_t)st.st_size);
            long got = 0;
            if (d) {
                while (got < st.st_size) {
                    long n = read(fd, d + got, (unsigned long)(st.st_size - got));
                    if (n <= 0) break;
                    got += n;
                }
                if (got == st.st_size && stbtt_InitFont(&g_font, d, 0)) {
                    g_font_data = d;
                    g_font_state = 1;
                    close(fd);
                    KLOG("libkairo: CJK font loaded\n");
                    return;
                }
                free(d);
            }
        }
        close(fd);
    }
    KLOG("libkairo: CJK font missing\n");
}

static int utf8_next(const unsigned char **pp)
{
    const unsigned char *p = *pp;
    unsigned c = *p++;
    if (c < 0x80) { }
    else if ((c & 0xE0) == 0xC0) { c = ((c & 0x1F) << 6) | (*p++ & 0x3F); }
    else if ((c & 0xF0) == 0xE0) { c = ((c & 0x0F) << 12) | ((p[0] & 0x3F) << 6) | (p[1] & 0x3F); p += 2; }
    else if ((c & 0xF8) == 0xF0) { c = ((c & 0x07) << 18) | ((p[0] & 0x3F) << 12) | ((p[1] & 0x3F) << 6) | (p[2] & 0x3F); p += 3; }
    else c = '?';
    *pp = p;
    return (int)c;
}

/* Strip <br>/<co=...> style tags; return a UTF-32 string with '\n' breaks. */
static int text_to_cps(const char *s, unsigned **out)
{
    int n = 0, cap = 64;
    unsigned *v = (unsigned *)malloc(sizeof(unsigned) * cap);
    const unsigned char *p = (const unsigned char *)s;
    if (!v) { *out = 0; return 0; }
    while (*p) {
        if (*p == '<') {
            const unsigned char *q = p + 1;
            while (*q && *q != '>') q++;
            int br = (q - p == 3 && (p[1] == 'b' || p[1] == 'B') && (p[2] == 'r' || p[2] == 'R'));
            p = *q ? q + 1 : q;
            if (br) v[n++] = '\n';
            if (n + 2 >= cap) { cap *= 2; v = (unsigned *)realloc(v, sizeof(unsigned) * cap); if (!v) { *out = 0; return 0; } }
            continue;
        }
        int cp = utf8_next(&p);
        if (cp == '\r') continue;
        v[n++] = (unsigned)cp;
        if (n + 2 >= cap) {
            cap *= 2;
            v = (unsigned *)realloc(v, sizeof(unsigned) * cap);
            if (!v) { *out = 0; return 0; }
        }
    }
    *out = v;
    return n;
}

static void font_measure(const unsigned *cps, int n, int size, int *ow, int *oh)
{
    font_load();
    if (g_font_state != 1 || size <= 0) { *ow = 1; *oh = 1; return; }
    float scale = stbtt_ScaleForPixelHeight(&g_font, (float)size);
    int ascent, descent, gap;
    stbtt_GetFontVMetrics(&g_font, &ascent, &descent, &gap);
    float line_h = (float)(ascent - descent + gap) * scale;
    if (line_h < size) line_h = (float)size;
    float maxw = 0, w = 0;
    int lines = 1;
    for (int i = 0; i < n; i++) {
        if (cps[i] == '\n') { if (w > maxw) maxw = w; w = 0; lines++; continue; }
        int adv, lsb;
        stbtt_GetCodepointHMetrics(&g_font, (int)cps[i], &adv, &lsb);
        w += (float)adv * scale;
        if (i + 1 < n && cps[i + 1] != '\n')
            w += (float)stbtt_GetCodepointKernAdvance(&g_font, (int)cps[i], (int)cps[i + 1]) * scale;
    }
    if (w > maxw) maxw = w;
    int wi = (int)ceilf(maxw) + 2;
    int hi = (int)ceilf((float)lines * line_h) + 2;
    *ow = wi > 0 ? wi : 1;
    *oh = hi > 0 ? hi : 1;
}

typedef struct { unsigned char *p; int len, cap; } png_mem;

static void png_write(void *ctx, void *data, int size)
{
    png_mem *m = (png_mem *)ctx;
    if (m->len + size > m->cap) {
        int cap = m->cap ? m->cap : 4096;
        while (cap < m->len + size) cap *= 2;
        unsigned char *np = (unsigned char *)realloc(m->p, (size_t)cap);
        if (!np) return;
        m->p = np; m->cap = cap;
    }
    memcpy(m->p + m->len, data, (size_t)size);
    m->len += size;
}

static unsigned char *font_png(const char *text, int color, int size, int *out_len)
{
    *out_len = 0;
    unsigned *cps = 0;
    int n = text_to_cps(text, &cps);
    if (!cps) return 0;
    int w, h;
    font_measure(cps, n, size, &w, &h);
    if (w > 4096) w = 4096;
    if (h > 4096) h = 4096;
    unsigned char *rgba = (unsigned char *)calloc((size_t)w * h, 4);
    if (!rgba) { free(cps); return 0; }
    if (g_font_state == 1 && size > 0) {
        float scale = stbtt_ScaleForPixelHeight(&g_font, (float)size);
        int ascent, descent, gap;
        stbtt_GetFontVMetrics(&g_font, &ascent, &descent, &gap);
        float line_h = (float)(ascent - descent + gap) * scale;
        if (line_h < size) line_h = (float)size;
        float baseline = 1.0f + (float)ascent * scale;
        float x = 1.0f;
        int cr = (color >> 16) & 255, cg = (color >> 8) & 255, cb = color & 255, ca = (color >> 24) & 255;
        if (ca == 0) ca = 255;
        for (int i = 0; i < n; i++) {
            if (cps[i] == '\n') { x = 1.0f; baseline += line_h; continue; }
            int adv, lsb;
            stbtt_GetCodepointHMetrics(&g_font, (int)cps[i], &adv, &lsb);
            int x0, y0, x1, y1;
            stbtt_GetCodepointBitmapBox(&g_font, (int)cps[i], scale, scale, &x0, &y0, &x1, &y1);
            {
                int gw = x1 - x0, gh = y1 - y0;
                if (gw > 0 && gh > 0) {
                    unsigned char *bm = (unsigned char *)malloc((size_t)gw * gh);
                    if (bm) {
                        stbtt_MakeCodepointBitmap(&g_font, bm, gw, gh, gw, scale, scale, (int)cps[i]);
                        int gx = (int)(x + (float)x0), gy = (int)(baseline + (float)y0);
                        for (int yy = 0; yy < gh; yy++) {
                            int dy = gy + yy;
                            if (dy < 0 || dy >= h) continue;
                            for (int xx = 0; xx < gw; xx++) {
                                int dx = gx + xx;
                                if (dx < 0 || dx >= w) continue;
                                unsigned cov = bm[yy * gw + xx];
                                if (!cov) continue;
                                unsigned a = (unsigned)ca * cov / 255;
                                unsigned char *d = rgba + ((size_t)dy * w + dx) * 4;
                                if (a > d[3]) { d[0] = (unsigned char)cr; d[1] = (unsigned char)cg; d[2] = (unsigned char)cb; d[3] = (unsigned char)a; }
                            }
                        }
                        free(bm);
                    }
                }
            }
            x += (float)adv * scale;
            if (i + 1 < n && cps[i + 1] != '\n')
                x += (float)stbtt_GetCodepointKernAdvance(&g_font, (int)cps[i], (int)cps[i + 1]) * scale;
        }
    }
    png_mem m = {0};
    if (stbi_write_png_to_func(png_write, &m, w, h, 4, rgba, w * 4) && m.p) {
        *out_len = m.len;
        free(rgba);
        free(cps);
        return m.p;
    }
    free(m.p); free(rgba); free(cps);
    return 0;
}

static jbyteArray u_fontsize(JNIEnv *e, jclass c, jstring text, jint size)
{
    (void)c;
    if (!text) return 0;
    const char *s = (*e)->GetStringUTFChars(e, text, 0);
    if (!s) return 0;
    unsigned *cps = 0;
    int n = text_to_cps(s, &cps);
    int w = 1, h = 1;
    if (cps) { font_measure(cps, n, size, &w, &h); free(cps); }
    (*e)->ReleaseStringUTFChars(e, text, s);
    unsigned char b[8];
    b[0] = (unsigned char)(w & 255); b[1] = (unsigned char)((w >> 8) & 255);
    b[2] = (unsigned char)((w >> 16) & 255); b[3] = (unsigned char)((w >> 24) & 255);
    b[4] = (unsigned char)(h & 255); b[5] = (unsigned char)((h >> 8) & 255);
    b[6] = (unsigned char)((h >> 16) & 255); b[7] = (unsigned char)((h >> 24) & 255);
    jbyteArray a = (*e)->NewByteArray(e, 8);
    if (a) (*e)->SetByteArrayRegion(e, a, 0, 8, (const jbyte *)b);
    return a;
}

static jbyteArray u_fontpng(JNIEnv *e, jclass c, jstring text, jint color, jint size)
{
    (void)c;
    if (!text) return 0;
    const char *s = (*e)->GetStringUTFChars(e, text, 0);
    if (!s) return 0;
    int len = 0;
    unsigned char *png = font_png(s, color, size, &len);
    (*e)->ReleaseStringUTFChars(e, text, s);
    if (!png || len <= 0) { free(png); return 0; }
    jbyteArray a = (*e)->NewByteArray(e, len);
    if (a) (*e)->SetByteArrayRegion(e, a, 0, len, (const jbyte *)png);
    free(png);
    return a;
}

static jbyteArray u_fontpng_bold(JNIEnv *e, jclass c, jstring text, jint color, jint size, jint ow, jint q)
{
    (void)ow; (void)q;
    return u_fontpng(e, c, text, color, size);
}

static const JNINativeMethod utility_methods[] = {
    { "getAppWidth",        "()I",                         (void*)u_getAppWidth },
    { "getAppHeight",       "()I",                         (void*)u_getAppHeight },
    { "getWidth",           "()I",                         (void*)u_getWidth },
    { "getHeight",          "()I",                         (void*)u_getHeight },
    { "getScaleRatio",      "(II)F",                       (void*)u_getScaleRatio2 },
    { "getScaleRatio",      "(IIII)F",                     (void*)u_getScaleRatio4 },
    { "getStatusBarHeight", "()I",                         (void*)u_getStatusBarHeight },
    { "getSystemBarHeight", "()I",                         (void*)u_getSystemBarHeight },
    { "getLanguage",        "(Landroid/content/Context;)I", (void*)u_getLanguage },
    { "getClockTime",       "()J",                         (void*)u_getClockTime },
    { "getLicenseCheck",    "()I",                         (void*)u_getLicense },
    { "getLicenseCheckV1",  "()I",                         (void*)u_getLicense },
    { "isFullscreen",       "()Z",                         (void*)u_false },
    { "isDebug",            "()Z",                         (void*)u_false },
    { "isTablet",           "()Z",                         (void*)u_false },
    { "checkPlayServices",  "()Z",                         (void*)u_false },
    { "isGooglePlayServicesAvailable", "()Z",              (void*)u_false },
    { "checkAdvertisingId", "()I",                         (void*)u_zero },
    { "googlePassCheck",    "()I",                         (void*)u_zero },
    { "safetyNetAttest",    "(II)I",                       (void*)u_zero },
    { "getPackageName",     "()Ljava/lang/String;",        (void*)u_pkg },
    { "getInstallReferrer", "()Ljava/lang/String;",        (void*)u_empty },
    { "getDefaultTimeZone", "()Ljava/lang/String;",        (void*)u_tz },
    { "getAdvertisingId",   "()Ljava/lang/String;",        (void*)u_adid },
    { "getInputPanelResult","()Ljava/lang/String;",        (void*)u_inputResult },
    { "getIntent",          "()Ljava/lang/String;",        (void*)u_empty },
    { "getIntentAction",    "()Ljava/lang/String;",        (void*)u_empty },
    { "getIntentExtras",    "()Ljava/lang/String;",        (void*)u_empty },
    { "getIntentPackage",   "()Ljava/lang/String;",        (void*)u_empty },
    { "getIntentScheme",    "()Ljava/lang/String;",        (void*)u_empty },
    { "getLaunchArguments", "()Ljava/lang/String;",        (void*)u_empty },
    { "getGCMRegistrationId","()Ljava/lang/String;",       (void*)u_empty },
    { "getParam",           "(Ljava/lang/String;)Ljava/lang/String;", (void*)u_empty },
    { "getErrMsg",          "()Ljava/lang/String;",        (void*)u_empty },
    { "getInputPanelResult","()Ljava/lang/String;",        (void*)u_inputResult },
    { "hasIntent",          "()Z",                         (void*)u_false },
    { "hasPermission",      "(Ljava/lang/String;)Z",       (void*)u_hasPermission },
    { "checkPermissionConfirmAfter", "(Ljava/lang/String;)Z", (void*)u_true },
    { "getBatteryInfo",     "()[I",                        (void*)u_battery },
    { "getNotificationData","()[Ljava/lang/String;",       (void*)u_emptyStrings },
    { "getPreference",      "(Ljava/lang/String;)[B",      (void*)u_getPref },
    { "getPreferenceKeys",  "()Ljava/lang/String;",         (void*)u_prefkeys },
    { "getFontTextureSize", "(Ljava/lang/String;I)[B",     (void*)u_fontsize },
    { "makeFontTexture",    "(Ljava/lang/String;II)[B",    (void*)u_fontpng },
    { "makeFontTextureBold","(Ljava/lang/String;IIII)[B",  (void*)u_fontpng_bold },
    { "showInputPanel",     "(Ljava/lang/String;Ljava/lang/String;ILjava/lang/String;Ljava/lang/String;I)Ljava/lang/String;", (void*)u_showInput },
    { "imeOnBlock",         "(Ljava/lang/String;II)Ljava/lang/String;", (void*)u_imeOnBlock },
    { "getNotificationFilter", "(Landroid/content/Context;)I", (void*)u_zero },
    { "getNotificationBackground", "(Landroid/content/Context;)Z", (void*)u_false },
    { "getTimeZoneSpan",    "(Ljava/lang/String;)I",       (void*)u_zero },
    { "showDialog",         "(ILjava/lang/String;Ljava/lang/String;)I", (void*)u_showDialog3 },
    { "showDialog",         "(ILjava/lang/String;Ljava/lang/String;Ljava/lang/Object;)I", (void*)u_showDialog },
    { "handleBonusActivityResult", "(IILandroid/content/Intent;)Z", (void*)u_handleBonus },
    { "onActivityResult",   "(IILandroid/content/Intent;)Z", (void*)u_handleBonus },
    { "showDetailsSettings","()V",                         (void*)u_null },
    { "launchSetting",      "()V",                         (void*)u_null },
    { "closeKairoClub",     "()Z",                         (void*)u_false },
    { "setParam",           "(Ljava/lang/String;Ljava/lang/String;)V", (void*)u_null },
    { "setEmptyIntent",     "()V",                         (void*)u_null },
    { "setDebug",           "(Z)V",                        (void*)u_null },
    { "setLanguage",        "(I)V",                        (void*)u_null },
    { "setNotificationFilter", "(I)V",                     (void*)u_null },
    { "setNotificationBackground", "(Z)V",                 (void*)u_null },
    { "setGCMRegistrationId", "(Ljava/lang/String;)V",     (void*)u_null },
    { "setClockTime",       "(JI)V",                       (void*)u_null },
    { "setResult",          "(ILjava/lang/String;)V",      (void*)u_null },
    { "setDebug",           "(Z)V",                        (void*)u_null },
    { "startLicenseCheck",  "()V",                         (void*)u_null },
    { "startLicenseCheckV1","()V",                         (void*)u_null },
    { "startAdvertisingId", "()V",                         (void*)u_null },
    { "destroyLicenseChecker", "()V",                      (void*)u_null },
    { "destroyGooglePassCheck", "()V",                     (void*)u_null },
    { "removeNotificationData", "()V",                     (void*)u_null },
    { "addNotificationData", "(Ljava/lang/String;)V",      (void*)u_null },
    { "sendNotification",   "(JLjava/lang/String;Ljava/lang/String;)V", (void*)u_null },
    { "cancelNotifications","(ZZ)V",                       (void*)u_null },
    { "requestPermission",  "(Ljava/lang/String;)V",       (void*)u_null },
    { "startInputPanel",    "(Ljava/lang/String;Ljava/lang/String;ILjava/lang/String;Ljava/lang/String;I)V", (void*)u_startInput },
    { "startInputPanel",   "(Ljava/lang/String;Ljava/lang/String;I)V", (void*)u_startInput },
    { "isEndInputPanel",    "()Z",                         (void*)u_inputDone },
    { "getResultInputPanel","()Ljava/lang/String;",        (void*)u_inputResult },
    { "startLanguagePanel", "([Ljava/lang/String;ILjava/lang/String;I)V", (void*)u_null },
    { "launchApplication",  "(Ljava/lang/String;Ljava/lang/String;)Z", (void*)u_false },
    { "fullscreen",         "(Z)V",                        (void*)u_null },
    { "vibrator",           "([J)V",                       (void*)u_null },
    { "showToast",          "(Ljava/lang/String;I)V",      (void*)u_null },
    { "putPreference",      "(Ljava/lang/String;[B)V",     (void*)u_putPref },
    { "removePreference",   "(Ljava/lang/String;)V",       (void*)u_removePref },
    { "existPreference",    "(Ljava/lang/String;)Z",       (void*)u_existPref },
    { "isInputPanelFinish","()Z",                          (void*)u_inputDone },
    { "isLanguagePanelFinish","()Z",                       (void*)u_false },
    { "fileExists",         "(Ljava/lang/String;)Z",       (void*)u_true },
    { "saveToSd",           "(Ljava/lang/String;[B)Z",     (void*)u_true },
    { "readFile",           "(Ljava/lang/String;)[B",      (void*)u_emptyBytes },
    { "installedApplicationList", "()Ljava/lang/String;",  (void*)u_empty },
    { "isInstalledApplication", "(Ljava/lang/String;)Z",   (void*)u_false },
};

static const JNINativeMethod config_methods[] = {
    { "init",    "(IZLjava/lang/String;)V",                     (void*)u_null },
    { "init",    "(IZLjava/lang/String;Ljava/lang/String;)V",   (void*)u_null },
    { "finish",  "()V",                                         (void*)u_null },
    { "getParam","(Ljava/lang/String;)Ljava/lang/String;",      (void*)u_empty },
    { "setParam","(Ljava/lang/String;Ljava/lang/String;)V",     (void*)u_null },
};

static const JNINativeMethod plugin_utility_methods[] = {
    { "CreateNotificationChannelIfNeeded", "()V", (void*)u_null },
    { "getPreferenceKeys", "()Ljava/lang/String;", (void*)u_prefkeys },
    { "getScaleRatio", "(II)F", (void*)u_getScaleRatio2 },
    { "getScaleRatio", "(IIII)F", (void*)u_getScaleRatio4 },
    { "onActivityResult",  "(IILandroid/content/Intent;)Z", (void*)u_handleBonus },
    { "handleBonusActivityResult", "(IILandroid/content/Intent;)Z", (void*)u_handleBonus },
    { "launchBonusFlow",   "(Ljava/lang/String;I)Ljava/lang/String;", (void*)u_empty },
    { "launchBonusFlowAsync", "(Ljava/lang/String;I)Lkairo/android/plugin/util/AsyncThread;", (void*)u_null },
    { "launchMailer",      "(Ljava/lang/String;Ljava/lang/String;)V", (void*)u_null },
    { "showPurchaseLog",   "(Ljava/lang/String;ILjava/lang/String;Z)I", (void*)u_zero },
};

static const JNINativeMethod display_methods[] = {
    { "getMetrics",     "(Landroid/util/DisplayMetrics;)V", (void*)d_getMetrics },
    { "getRealMetrics", "(Landroid/util/DisplayMetrics;)V", (void*)d_getMetrics },
    { "getRealSize",    "(Landroid/graphics/Point;)V",      (void*)d_getRealSize },
};

static const JNINativeMethod gles_methods[] = {
    { "glGetString", "(I)Ljava/lang/String;", (void*)gl_getString },
};

/* Kairosoft ad wrappers: return harmless objects/values */
static jobject ad_create(JNIEnv *e, jclass c, jint i, jstring s, jboolean z)
{ (void)i; (void)s; (void)z; return (*e)->AllocObject(e, c); }
static jobject ad_create4(JNIEnv *e, jclass c, jint i, jstring s, jboolean z, jint j)
{ (void)i; (void)s; (void)z; (void)j; return (*e)->AllocObject(e, c); }
static jobject inter_create(JNIEnv *e, jclass c, jstring s)
{ (void)s; return (*e)->AllocObject(e, c); }
static jint ad_zero(JNIEnv *e, jobject self) { (void)e; (void)self; return 0; }
static jboolean ad_false(JNIEnv *e, jobject self) { (void)e; (void)self; return JNI_FALSE; }
static jint inter_state(JNIEnv *e, jobject self) { (void)e; (void)self; return 3; }
static const JNINativeMethod ad_static[] = {
    { "createAdMobView", "(ILjava/lang/String;Z)Lkairo/android/plugin/ad/AdMobView;", (void*)ad_create },
    { "createAdMobView", "(ILjava/lang/String;ZI)Lkairo/android/plugin/ad/AdMobView;", (void*)ad_create4 },
    { "removeAdMobView", "()V", (void*)u_null },
};
static const JNINativeMethod ad_inst[] = {
    { "getAdHeight", "()I", (void*)ad_zero },
    { "isLoad", "()Z", (void*)ad_false },
    { "isStart", "()Z", (void*)ad_false },
    { "start", "()V", (void*)u_null },
    { "stop", "()V", (void*)u_null },
    { "show", "()V", (void*)u_null },
    { "hide", "()V", (void*)u_null },
    { "isVisible", "()Z", (void*)ad_false },
    { "setVisible", "(Z)V", (void*)u_null },
    { "destroy", "()V", (void*)u_null },
    { "dispose", "()V", (void*)u_null },
};
static const JNINativeMethod inter_static[] = {
    { "startInterstitialAd", "(Ljava/lang/String;)Lkairo/android/plugin/ad/Interstitial;", (void*)inter_create },
};
static const JNINativeMethod inter_inst[] = {
    { "getState", "()I", (void*)inter_state },
    { "show", "()V", (void*)u_null },
    { "stop", "()V", (void*)u_null },
    { "dismiss", "()V", (void*)u_null },
};

/* java.util.TimeZone: Kairosoft reads the default zone at startup */
static jstring tz_id(JNIEnv *e, jobject self) { (void)self; return (*e)->NewStringUTF(e, "Asia/Tokyo"); }
static jint tz_zero(JNIEnv *e, jobject self) { (void)e; (void)self; return 0; }
static jobject tz_default(JNIEnv *e, jclass c) { return (*e)->AllocObject(e, c); }
static const JNINativeMethod tz_static[] = {
    { "getDefault", "()Ljava/lang/Object;", (void*)tz_default },
    { "getTimeZone", "(Ljava/lang/String;)Ljava/lang/Object;", (void*)tz_default },
};
static const JNINativeMethod tz_inst[] = {
    { "getID", "()Ljava/lang/String;", (void*)tz_id },
    { "getOffset", "(J)I", (void*)tz_zero },
    { "getRawOffset", "()I", (void*)tz_zero },
};

static int reg_class(JNIEnv *env, jclass c, const JNINativeMethod *m, int n, int is_static)
{
    if (!c) { KLOG("libkairo: null class\n"); return 0; }
    /* fakejni RegisterNatives only hooks existing method entries: create them first */
    for (int i = 0; i < n; i++) {
        if (is_static) (*env)->GetStaticMethodID(env, c, m[i].name, m[i].signature);
        else (*env)->GetMethodID(env, c, m[i].name, m[i].signature);
    }
    if ((*env)->RegisterNatives(env, c, m, n) != 0) {
        KLOG("libkairo: RegisterNatives failed\n");
        return 0;
    }
    return 1;
}

static int reg(JNIEnv *env, const char *name, const JNINativeMethod *m, int n, int is_static)
{
    jclass c = (*env)->FindClass(env, name);
    if (!c) { KLOG("libkairo: FindClass failed\n"); return 0; }
    int r = reg_class(env, c, m, n, is_static);
    {
        char b[160];
        int k = snprintf(b, sizeof b, "libkairo: reg %s -> %d\n", name, r);
        if (k > 0) write(2, b, (unsigned long)k);
    }
    return r;
}

static void reg_display_object(JNIEnv *env)
{
    jclass up = (*env)->FindClass(env, "com/unity3d/player/UnityPlayer");
    if (!up) { KLOG("libkairo: no UnityPlayer\n"); return; }
    jfieldID f = (*env)->GetStaticFieldID(env, up, "currentActivity", "Landroid/app/Activity;");
    if (!f) { KLOG("libkairo: no currentActivity\n"); return; }
    jobject act = (*env)->GetStaticObjectField(env, up, f);
    if (!act) { KLOG("libkairo: no activity\n"); return; }
    jclass ac = (*env)->GetObjectClass(env, act);
    jmethodID gs = (*env)->GetMethodID(env, ac, "getSystemService", "(Ljava/lang/String;)Ljava/lang/Object;");
    if (!gs) { KLOG("libkairo: no getSystemService\n"); return; }
    jstring w = (*env)->NewStringUTF(env, "window");
    jobject wm = (*env)->CallObjectMethod(env, act, gs, w);
    if (!wm) { KLOG("libkairo: no window manager\n"); return; }
    jclass wc = (*env)->GetObjectClass(env, wm);
    jmethodID gd = (*env)->GetMethodID(env, wc, "getDefaultDisplay", "()Landroid/view/Display;");
    if (!gd) { KLOG("libkairo: no getDefaultDisplay\n"); return; }
    jobject d = (*env)->CallObjectMethod(env, wm, gd);
    if (!d) { KLOG("libkairo: no display\n"); return; }
    jclass dc = (*env)->GetObjectClass(env, d);
    {
        int ok = reg_class(env, dc, display_methods, (int)(sizeof display_methods / sizeof display_methods[0]), 0);
        int oks = reg_class(env, dc, display_methods, (int)(sizeof display_methods / sizeof display_methods[0]), 1);
        jmethodID gm = (*env)->GetMethodID(env, dc, "getMetrics", "(Landroid/util/DisplayMetrics;)V");
        jmethodID gr = (*env)->GetMethodID(env, dc, "getRealSize", "(Landroid/graphics/Point;)V");
        char bb[96];
        int nn = snprintf(bb, sizeof bb, "libkairo: display reg=%d,%d ids=%p,%p\n", ok, oks, (void*)gm, (void*)gr);
        if (nn > 0) write(2, bb, (unsigned long)nn);
    }
}

__attribute__((visibility("default")))
void kairo_init(JavaVM *vm, void *reserved)
{
    (void)reserved;
    JNIEnv *env = 0;
    if (!vm || (*vm)->GetEnv(vm, (void **)&env, JNI_VERSION_1_6) != JNI_OK || !env) {
        KLOG("libkairo: GetEnv failed\n");
        return;
    }
    KLOG("libkairo: registering Kairosoft/Android stubs\n");
    reg(env, "kairo/android/plugin/Utility", utility_methods, (int)(sizeof utility_methods / sizeof utility_methods[0]), 1);
    reg(env, "kairo/android/plugin/Config",  config_methods,  (int)(sizeof config_methods / sizeof config_methods[0]), 1);
    reg(env, "plugin/Config",                config_methods,  (int)(sizeof config_methods / sizeof config_methods[0]), 1);
    reg(env, "plugin/Utility",               plugin_utility_methods, (int)(sizeof plugin_utility_methods / sizeof plugin_utility_methods[0]), 1);
    reg(env, "android/view/Display",         display_methods, (int)(sizeof display_methods / sizeof display_methods[0]), 0);
    reg(env, "android/view/Display",         display_methods, (int)(sizeof display_methods / sizeof display_methods[0]), 1);
    reg(env, "android/opengl/GLES20",        gles_methods,    (int)(sizeof gles_methods / sizeof gles_methods[0]), 1);
    reg_display_object(env);
    reg(env, "java/util/TimeZone", tz_static, (int)(sizeof tz_static / sizeof tz_static[0]), 1);
    reg(env, "java/util/TimeZone", tz_inst,   (int)(sizeof tz_inst / sizeof tz_inst[0]), 0);
    reg(env, "kairo/android/plugin/ad/AdMobView",    ad_static, (int)(sizeof ad_static / sizeof ad_static[0]), 1);
    reg(env, "kairo/android/plugin/ad/AdMobView",    ad_inst,   (int)(sizeof ad_inst / sizeof ad_inst[0]), 0);
    reg(env, "kairo/android/plugin/ad/Interstitial", inter_static, (int)(sizeof inter_static / sizeof inter_static[0]), 1);
    reg(env, "kairo/android/plugin/ad/Interstitial", inter_inst,   (int)(sizeof inter_inst / sizeof inter_inst[0]), 0);
    KLOG("libkairo: done\n");
}

