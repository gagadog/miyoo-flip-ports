/*
  Miyoo radial menu plugin for Elona.
  Reads the gamepad directly from evdev, draws through the game's overlay API,
  and tells the SDL layer to hide gamepad input from the game while the wheel
  is open.
*/
#define _GNU_SOURCE
#include <SDL3/SDL.h>
#include <dlfcn.h>
#include <fcntl.h>
#include <linux/input.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <time.h>

static void (*ov_begin)(void);
static void (*ov_rect)(float, float, float, float, int, int, int, int);
static void (*ov_text)(float, float, const char *, int, int, int, int, int);
static float (*ov_text_width)(const char *, int);
static void (*ov_end)(void);

static bool (*p_SDL_PushEvent)(const SDL_Event *);
static SDL_Scancode (*p_SDL_GetScancodeFromKey)(SDL_Keycode, SDL_Keymod *);
static void (*p_SetRadial)(int);
static void (*p_KeyDown)(int);
static void (*p_KeyUp)(int);
typedef void (*PushKeyFn)(const void *);
static PushKeyFn p_PushKey;
static void (*p_VBtn)(int, int);
static int (*p_TextActive)(void);
static int (*p_OSKOpen)(void);
typedef void (*PushTextFn)(const void *);
static PushTextFn p_PushText;
static void (*p_ReqQuit)(void);
static void (*p_SetTouchVisible)(bool);
static void (*p_SetQuickMenu)(bool);

typedef struct { char key[16]; char label[64]; } Slot;
static Slot wheel[2][8];
static Slot direct[2][3];   /* per-wheel direct shortcut keys */

static int pad_fd = -1;
static int cur_key[KEY_MAX + 1];
static int prev_key[KEY_MAX + 1];
static int cur_abs[ABS_MAX + 1];
static int abs_center[ABS_MAX + 1];
static int prev_hat_x, prev_hat_y;
static void read_pad(void);
static Uint64 input_ready;
static Uint64 suppress_until;
static Uint64 quit_combo_since;
static SDL_Keycode pending_key;
static Uint64 pending_at;
static Uint64 pending_vbtn_at;
static int pending_vbtn_button = -1;

static bool kbd_open;
static int kbd_row, kbd_col, kbd_shift;
static const char *kbd_lower[4] = { "1234567890-=", "qwertyuiop[]", "asdfghjkl;'", "zxcvbnm,./\\" };
static const char *kbd_upper[4] = { "!@#$%^&*()_+", "QWERTYUIOP{}", "ASDFGHJKL:\"", "ZXCVBNM<>?|" };
static const char *kbd_actions[7] = { "SHIFT", "SPACE", "ENTER", "ESC", "TAB", "DEL", "CLOSE" };
static void logmsg(const char *s);
static Uint64 now_ms(void);
static void close_kbd(void)
{
    kbd_open = false;
    /* Keep the game's gamepad neutral for a moment so the B press that
       closes the keyboard is not also seen by the game. */
    suppress_until = now_ms() + 300;
    logmsg("[radial] kbd close\n");
}

static void kbd_move(int dr, int dc);
static void kbd_press(void);
static void close_kbd(void);
static void kbd_move(int dr, int dc);
static void kbd_press(void);
static bool wheel_open;
static int active_wheel;
static int selection = -1;
static Uint64 next_open_try;


typedef struct { char *text; int w, h; unsigned char *pix; } LabelBmp;
static void logmsg(const char *s);

static LabelBmp *bmps;
static int nbmps;
static unsigned char *binbuf;

static void load_bmps(void)
{
    const char *root = getenv("ELONA_ROOT");
    if (!root || !*root) root = "/mnt/SDCARD/App/Elona";
    char path[512];
    snprintf(path, sizeof(path), "%s/radial_labels.bin", root);
    FILE *f = fopen(path, "rb");
    if (!f) { logmsg("[radial] no label bitmap\n"); return; }
    fseek(f, 0, SEEK_END);
    long sz = ftell(f);
    fseek(f, 0, SEEK_SET);
    if (sz < 8) { fclose(f); return; }
    binbuf = (unsigned char *)malloc((size_t)sz);
    if (!binbuf) { fclose(f); return; }
    if (fread(binbuf, 1, (size_t)sz, f) != (size_t)sz) { fclose(f); free(binbuf); binbuf = NULL; return; }
    fclose(f);
    if (memcmp(binbuf, "RLB1", 4) != 0) return;
    unsigned int count;
    memcpy(&count, binbuf + 4, 4);
    bmps = (LabelBmp *)calloc(count, sizeof(LabelBmp));
    if (!bmps) return;
    unsigned char *p = binbuf + 8;
    unsigned char *end = binbuf + sz;
    for (unsigned int i = 0; i < count && p + 6 <= end; i++) {
        unsigned short w, h, len;
        memcpy(&w, p, 2); memcpy(&h, p + 2, 2); memcpy(&len, p + 4, 2);
        p += 6;
        if (p + len + (size_t)w * h > end) break;
        bmps[i].text = (char *)malloc((size_t)len + 1);
        if (!bmps[i].text) break;
        memcpy(bmps[i].text, p, len);
        bmps[i].text[len] = 0;
        bmps[i].w = w; bmps[i].h = h;
        p += len;
        bmps[i].pix = p;
        p += (size_t)w * h;
        nbmps++;
    }
    {
        char b[64];
        snprintf(b, sizeof(b), "[radial] labels=%d\n", nbmps);
        logmsg(b);
    }
}

static LabelBmp *find_bmp(const char *text)
{
    for (int i = 0; i < nbmps; i++) {
        if (!strcmp(bmps[i].text, text)) return &bmps[i];
    }
    return NULL;
}

static void draw_bmp(const LabelBmp *b, float x, float y, int r, int g, int bl)
{
    if (!b) return;
    for (int yy = 0; yy < b->h; yy++) {
        int xx = 0;
        const unsigned char *row = b->pix + (size_t)yy * b->w;
        while (xx < b->w) {
            while (xx < b->w && !row[xx]) xx++;
            int s = xx;
            while (xx < b->w && row[xx]) xx++;
            if (xx > s) {
                ov_rect(x + s, y + yy, (float)(xx - s), 1.0f, r, g, bl, 255);
            }
        }
    }
}

static int bmp_width(const LabelBmp *b) { return b ? b->w : 0; }

/* Draw text using the pre-rendered bitmaps.  Unknown strings fall back to
   drawing each ASCII character from the bitmap table. */
static void draw_text_bmp(const char *text, float x, float y, int r, int g, int bl)
{
    LabelBmp *b = find_bmp(text);
    if (b) { draw_bmp(b, x, y, r, g, bl); return; }
    float cx = x;
    for (const char *p = text; *p; p++) {
        char one[2] = { *p, 0 };
        LabelBmp *c = find_bmp(one);
        if (c) { draw_bmp(c, cx, y, r, g, bl); cx += c->w + 1; }
        else cx += 8;
    }
}

static float text_bmp_width(const char *text)
{
    LabelBmp *b = find_bmp(text);
    if (b) return (float)b->w;
    float w = 0;
    for (const char *p = text; *p; p++) {
        char one[2] = { *p, 0 };
        LabelBmp *c = find_bmp(one);
        w += c ? (float)c->w + 1.0f : 8.0f;
    }
    return w;
}

static const char *default_cfg =
    "L 0 f 射击\nL 1 * 瞄准\nL 2 A 装弹\nL 3 a 特技\n"
    "L 4 v 施法\nL 5 Z 魔杖\nL 6 T 投掷\nL 7 b 冲撞\n"
    "R 0 g 拾取\nR 1 e 进食\nR 2 q 饮用\nR 3 r 阅读\n"
    "R 4 w 装备\nR 5 t 使用\nR 6 X 道具明细\nR 7 d 丢弃\n"
    "R1 z 行为菜单\nL2 x 重复应用\nR2 c 角色状态\n";

static void logmsg(const char *s) { (void)!write(2, s, strlen(s)); }

static Uint64 now_ms(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (Uint64)ts.tv_sec * 1000 + (Uint64)ts.tv_nsec / 1000000;
}

static void load_cfg(void)
{
    const char *root = getenv("ELONA_ROOT");
    if (!root || !*root) root = "/mnt/SDCARD/App/Elona";
    char path[512];
    snprintf(path, sizeof(path), "%s/radial.cfg", root);

    for (int w = 0; w < 2; w++) {
        for (int i = 0; i < 8; i++) {
            snprintf(wheel[w][i].key, sizeof(wheel[w][i].key), "-");
            snprintf(wheel[w][i].label, sizeof(wheel[w][i].label), "-");
        }
    }
    const char *dflt[2][3][2] = {
        { { "z", "行为菜单" }, { "x", "重复应用" }, { "c", "角色状态" } },
        { { "g", "拾取" },     { "e", "进食" },     { "q", "饮用" } }
    };
    for (int w = 0; w < 2; w++)
        for (int d = 0; d < 3; d++) {
            snprintf(direct[w][d].key, sizeof(direct[w][d].key), "%s", dflt[w][d][0]);
            snprintf(direct[w][d].label, sizeof(direct[w][d].label), "%s", dflt[w][d][1]);
        }

    FILE *f = fopen(path, "rb");
    if (!f) { f = fmemopen((void *)default_cfg, strlen(default_cfg), "rb"); if (!f) return; }
    char line[256];
    while (fgets(line, sizeof(line), f)) {
        if (line[0] == '#' || line[0] == '\n' || line[0] == '\r') continue;
        char menu[8], key[24], label[128]; int slot;
        if (sscanf(line, "%7s %d %23s %127[^\n]", menu, &slot, key, label) == 4) {
            if ((!strcmp(menu, "L") || !strcmp(menu, "R")) && slot >= 0 && slot < 8) {
                int w = (menu[0] == 'L') ? 0 : 1;
                snprintf(wheel[w][slot].key, sizeof(wheel[w][slot].key), "%s", key);
                snprintf(wheel[w][slot].label, sizeof(wheel[w][slot].label), "%s", label);
            } else if ((!strcmp(menu, "LD") || !strcmp(menu, "RD")) && slot >= 0 && slot < 3) {
                int w = (menu[0] == 'L') ? 0 : 1;
                snprintf(direct[w][slot].key, sizeof(direct[w][slot].key), "%s", key);
                snprintf(direct[w][slot].label, sizeof(direct[w][slot].label), "%s", label);
            }
        } else if (sscanf(line, "%7s %23s %127[^\n]", menu, key, label) == 3) {
            int d = !strcmp(menu, "R1") ? 0 : (!strcmp(menu, "L2") ? 1 : (!strcmp(menu, "R2") ? 2 : -1));
            if (d >= 0) {
                snprintf(direct[0][d].key, sizeof(direct[0][d].key), "%s", key);
                snprintf(direct[0][d].label, sizeof(direct[0][d].label), "%s", label);
            }
        }
    }
    fclose(f);
}

static bool open_pad(void)
{
    FILE *f = fopen("/proc/bus/input/devices", "r");
    if (!f) return false;
    char line[256], evname[32] = { 0 };
    int in_pad = 0;
    while (fgets(line, sizeof(line), f)) {
        if (strstr(line, "Name=\"MIYOO Player1\"")) in_pad = 1;
        if (in_pad && strstr(line, "Handlers=")) {
            char *p = strstr(line, "event");
            if (p) {
                int i = 0;
                while (p[i] && p[i] != ' ' && i < (int)sizeof(evname) - 1) {
                    evname[i] = p[i]; i++;
                }
                evname[i] = 0;
            }
            break;
        }
    }
    fclose(f);
    if (!evname[0]) return false;
    char path[64];
    snprintf(path, sizeof(path), "/dev/input/%s", evname);
    pad_fd = open(path, O_RDONLY | O_NONBLOCK | O_CLOEXEC);
    if (pad_fd < 0) return false;
    {
        char b[96];
        snprintf(b, sizeof(b), "[radial] evdev %s fd=%d\n", path, pad_fd);
        logmsg(b);
    }
    /* drain the initial state, then ignore input briefly to avoid phantom presses */
    read_pad();
    memcpy(prev_key, cur_key, sizeof(prev_key));
    memcpy(abs_center, cur_abs, sizeof(abs_center));
    input_ready = now_ms() + 1500;
    return true;
}

static void read_pad(void)
{
    struct input_event evs[64];
    ssize_t n;
    while ((n = read(pad_fd, evs, sizeof(evs))) > 0) {
        int cnt = (int)(n / (ssize_t)sizeof(evs[0]));
        for (int i = 0; i < cnt; i++) {
            if (evs[i].type == EV_KEY && evs[i].code <= KEY_MAX) {
                cur_key[evs[i].code] = evs[i].value;
            } else if (evs[i].type == EV_ABS && evs[i].code <= ABS_MAX) {
                cur_abs[evs[i].code] = evs[i].value;
            }
        }
    }
}

static SDL_Keycode key_from_name(const char *name)
{
    if (!name || !*name) return SDLK_UNKNOWN;
    if (!strcmp(name, "Tab")) return SDLK_TAB;
    if (!strcmp(name, "Shift")) return SDLK_LSHIFT;
    if (!strcmp(name, "Enter") || !strcmp(name, "Return")) return SDLK_RETURN;
    if (!strcmp(name, "Esc")) return SDLK_ESCAPE;
    if (!strcmp(name, "Space")) return SDLK_SPACE;
    if (name[0] == 'F' && name[1] >= '1' && name[1] <= '9') return (SDL_Keycode)(SDLK_F1 + atoi(name + 1) - 1);
    if (name[1] == 0) return (SDL_Keycode)(unsigned char)name[0];
    return SDLK_UNKNOWN;
}

/* Build a libc++ short std::string (24-byte object): byte0 = len<<1,
   characters inline, LSB 0 means short representation. */
static void native_push_key(const char *s)
{
    if (!p_PushKey || !s) return;
    size_t n = strlen(s);
    if (n > 22) return;
    unsigned char buf[24];
    memset(buf, 0, sizeof(buf));
    buf[0] = (unsigned char)(n << 1);
    memcpy(buf + 1, s, n);
    p_PushKey(buf);
}

static void native_push_text(const char *s)
{
    if (!p_PushText || !s) return;
    size_t n = strlen(s);
    if (n > 22) return;
    unsigned char buf[24];
    memset(buf, 0, sizeof(buf));
    buf[0] = (unsigned char)(n << 1);
    memcpy(buf + 1, s, n);
    p_PushText(buf);
}

static const char *key_chars(const char *name)
{
    if (!name) return NULL;
    if (!strcmp(name, "Esc")) return "\x1b";
    if (!strcmp(name, "Enter") || !strcmp(name, "Return")) return "\r";
    if (!strcmp(name, "Space")) return " ";
    if (!strcmp(name, "Tab")) return "\t";
    return name;
}

static void push_menu_esc(void)
{
    if (p_KeyDown && p_KeyUp) {
        p_KeyDown((int)SDLK_ESCAPE);
        pending_key = SDLK_ESCAPE;
        pending_at = now_ms() + 150;
        logmsg("[radial] menu esc state\n");
        return;
    }
    if (p_SDL_PushEvent && p_SDL_GetScancodeFromKey) {
        SDL_Keymod mod = SDL_KMOD_NONE;
        SDL_Scancode sc = p_SDL_GetScancodeFromKey(SDLK_ESCAPE, &mod);
        SDL_Event e;
        SDL_zero(e);
        e.type = SDL_EVENT_KEY_DOWN;
        e.key.reserved = 0x4F534B32u;
        e.key.scancode = sc;
        e.key.key = SDLK_ESCAPE;
        e.key.mod = mod;
        e.key.down = true;
        p_SDL_PushEvent(&e);
        SDL_zero(e);
        e.type = SDL_EVENT_KEY_UP;
        e.key.reserved = 0x4F534B32u;
        e.key.scancode = sc;
        e.key.key = SDLK_ESCAPE;
        e.key.mod = mod;
        e.key.down = false;
        p_SDL_PushEvent(&e);
        logmsg("[radial] menu esc event\n");
        return;
    }
    if (p_PushKey) {
        native_push_key("\x1b");
        logmsg("[radial] menu esc native\n");
    }
}

static void push_key(const char *name)
{
    if (!strcmp(name, "Esc")) {
        push_menu_esc();
        return;
    }
    if ((!strcmp(name, "Enter") || !strcmp(name, "Return") || !strcmp(name, "Tab")) && p_KeyDown && p_KeyUp) {
        SDL_Keycode kc = key_from_name(name);
        if (kc != SDLK_UNKNOWN) {
            p_KeyDown((int)kc);
            pending_key = kc;
            pending_at = now_ms() + 150;
            char b[80]; snprintf(b, sizeof(b), "[radial] key %s (state)\n", name); logmsg(b);
            return;
        }
    }
    if ((!strcmp(name, "Shift") || !strcmp(name, "Ctrl") || !strcmp(name, "Alt")) && p_KeyDown && p_KeyUp) {
        SDL_Keycode kc = key_from_name(name);
        if (kc != SDLK_UNKNOWN) {
            p_KeyDown((int)kc);
            pending_key = kc;
            pending_at = now_ms() + 150;
            logmsg("[radial] modifier key\n");
            return;
        }
    }
    if (p_PushKey) {
        const char *chars = key_chars(name);
        if (chars) {
            native_push_key(chars);
            char b[80]; snprintf(b, sizeof(b), "[radial] key %s\n", name); logmsg(b);
            return;
        }
    }
    if (!p_SDL_PushEvent) return;
    SDL_Keycode kc = key_from_name(name);
    if (kc == SDLK_UNKNOWN) return;

    if (p_KeyDown && p_KeyUp) {
        p_KeyDown((int)kc);
        pending_key = kc;
        pending_at = now_ms() + 120;
    } else {
        SDL_Keymod mod = SDL_KMOD_NONE;
        SDL_Scancode sc = p_SDL_GetScancodeFromKey(kc, &mod);
        SDL_Event e;
        SDL_zero(e); e.type = SDL_EVENT_KEY_DOWN; e.key.scancode = sc; e.key.key = kc; e.key.mod = mod; e.key.down = true;
        p_SDL_PushEvent(&e);
        SDL_zero(e); e.type = SDL_EVENT_KEY_UP; e.key.scancode = sc; e.key.key = kc; e.key.mod = mod; e.key.down = false;
        p_SDL_PushEvent(&e);
    }
    char b[80]; snprintf(b, sizeof(b), "[radial] key %s\n", name); logmsg(b);
}

static int stick_dir(float x, float y)
{
    if (x > -0.35f && x < 0.35f && y > -0.35f && y < 0.35f) return -1;
    float a = atan2f(x, -y);
    int s = (int)roundf(a / (3.14159265358979323846f / 4.0f));
    return (s + 8) % 8;
}

static void set_open(bool on)
{
    wheel_open = on;
    if (!p_SetRadial) { logmsg("[radial] no flag fn\n"); return; }
    if (on) {
        suppress_until = 0;
        p_SetRadial(1);
        logmsg("[radial] open\n");
    } else {
        /* Keep the game's gamepad neutral for a few frames after closing so
           the Y/B press that closed the wheel is not also seen by the game. */
        suppress_until = now_ms() + 300;
        logmsg("[radial] close\n");
    }
}

void elona_native_tick(void)
{
    if (pending_vbtn_at && p_VBtn && now_ms() >= pending_vbtn_at) {
        if (pending_vbtn_button >= 0) p_VBtn(pending_vbtn_button, 0);
        pending_vbtn_button = -1;
        pending_vbtn_at = 0;
    }
    if (pending_key && p_KeyUp && now_ms() >= pending_at) {
        p_KeyUp((int)pending_key);
        pending_key = 0;
    }
    if (access("/tmp/radial_vbtn", F_OK) == 0) {
        FILE *vf = fopen("/tmp/radial_vbtn", "rb");
        int b = -1;
        if (vf) { if (fscanf(vf, "%d", &b) != 1) b = -1; fclose(vf); }
        unlink("/tmp/radial_vbtn");
        if (p_VBtn && b >= 0 && b < SDL_GAMEPAD_BUTTON_COUNT) {
            p_VBtn(b, 1);
            pending_vbtn_button = b;
            pending_vbtn_at = now_ms() + 160;
            char lb[64]; snprintf(lb, sizeof(lb), "[radial] vbtn %d\n", b); logmsg(lb);
        }
    }
    if (access("/tmp/radial_quit", F_OK) == 0) {
        unlink("/tmp/radial_quit");
        if (p_ReqQuit) { p_ReqQuit(); logmsg("[radial] request_quit debug\n"); }
    }
    if (access("/tmp/radial_kbd", F_OK) == 0) {
        unlink("/tmp/radial_kbd");
        kbd_open = !kbd_open;
        if (kbd_open) { kbd_row = 1; kbd_col = 0; kbd_shift = 0; if (p_SetRadial) p_SetRadial(1); logmsg("[radial] kbd open (debug)\n"); }
        else { suppress_until = now_ms() + 300; logmsg("[radial] kbd close (debug)\n"); }
    }
    if (access("/tmp/radial_osk", F_OK) == 0) {
        unlink("/tmp/radial_osk");
        if (p_SDL_PushEvent && p_SDL_GetScancodeFromKey) {
            SDL_Keymod mod = SDL_KMOD_NONE;
            SDL_Scancode sc = p_SDL_GetScancodeFromKey(SDLK_ESCAPE, &mod);
            SDL_Event e;
            SDL_zero(e);
            e.type = SDL_EVENT_KEY_DOWN;
            e.key.scancode = sc;
            e.key.key = SDLK_ESCAPE;
            e.key.mod = mod;
            e.key.down = true;
            p_SDL_PushEvent(&e);
            logmsg("[radial] osk debug\n");
        }
    }
    if (access("/tmp/radial_start", F_OK) == 0) {
        unlink("/tmp/radial_start");
        if (wheel_open) set_open(false);
        push_key("S");
        logmsg("[radial] start=S (debug)\n");
    }
    if (access("/tmp/radial_menu", F_OK) == 0) {
        unlink("/tmp/radial_menu");
        if (p_VBtn) {
            p_VBtn(SDL_GAMEPAD_BUTTON_LEFT_STICK, 1);
            pending_vbtn_at = now_ms() + 160;
            logmsg("[radial] menu via L3 (debug)\n");
        }
    }
    if (access("/tmp/radial_wheel", F_OK) == 0) {
        FILE *wf = fopen("/tmp/radial_wheel", "rb");
        if (wf) {
            char wb[8] = {0};
            size_t n = fread(wb, 1, sizeof(wb) - 1, wf);
            wb[n] = 0;
            fclose(wf);
            active_wheel = atoi(wb) ? 1 : 0;
        }
        unlink("/tmp/radial_wheel");
    }
    if (access("/tmp/radial_key", F_OK) == 0) {
        char kb[32] = {0};
        FILE *kf = fopen("/tmp/radial_key", "rb");
        if (kf) {
            size_t n = fread(kb, 1, sizeof(kb) - 1, kf);
            kb[n] = 0;
            fclose(kf);
            char *nl = strchr(kb, '\n');
            if (nl) *nl = 0;
        }
        unlink("/tmp/radial_key");
        if (kb[0]) push_key(kb);
    }
    if (pad_fd < 0) {
        if (now_ms() < next_open_try) return;
        next_open_try = now_ms() + 2000;
        if (!open_pad()) return;
    }
    read_pad();

    if (now_ms() < input_ready) {
        memcpy(prev_key, cur_key, sizeof(prev_key));
        return;
    }

    int y = cur_key[BTN_X] || cur_key[BTN_Y];   /* physical Y (either mapping) */
    int b = cur_key[BTN_A];   /* physical B */
    int r1 = cur_key[BTN_TR];
    int l2 = cur_key[BTN_TL2];
    int r2 = cur_key[BTN_TR2];

    float lx = (float)(cur_abs[ABS_X] - abs_center[ABS_X]) / 32767.0f;
    float ly = (float)(cur_abs[ABS_Y] - abs_center[ABS_Y]) / 32767.0f;
    float rx = (float)(cur_abs[ABS_RX] - abs_center[ABS_RX]) / 32767.0f;
    float ry = (float)(cur_abs[ABS_RY] - abs_center[ABS_RY]) / 32767.0f;
    float ml = lx * lx + ly * ly;
    float mr = rx * rx + ry * ry;

    /* ---- overlay virtual keyboard (MENU opens SDL's OSK) ---- */
    {
        if (!kbd_open && cur_key[BTN_SELECT] && !prev_key[BTN_SELECT]) {
            kbd_open = true;
            kbd_row = 1;
            kbd_col = 0;
            kbd_shift = 0;
            if (wheel_open) set_open(false);
            if (p_SetRadial) p_SetRadial(1);   /* keep the game from seeing keys */
            logmsg("[radial] kbd open\n");
        }
        {
            int hx = cur_abs[ABS_HAT0X], hy = cur_abs[ABS_HAT0Y];
            if (kbd_open) {
                if (hx > 0 && prev_hat_x <= 0) kbd_move(0, 1);
                else if (hx < 0 && prev_hat_x >= 0) kbd_move(0, -1);
                if (hy > 0 && prev_hat_y <= 0) kbd_move(1, 0);
                else if (hy < 0 && prev_hat_y >= 0) kbd_move(-1, 0);
            }
            prev_hat_x = hx;
            prev_hat_y = hy;
        }
        if (kbd_open) {
            if ((cur_key[BTN_X] || cur_key[BTN_Y]) && !(prev_key[BTN_X] || prev_key[BTN_Y])) kbd_press();   /* physical Y, like the wheel */
            if (cur_key[BTN_A] && !prev_key[BTN_A]) close_kbd();           /* physical B */
            if (cur_key[BTN_START] && !prev_key[BTN_START] && p_KeyDown) {
                p_KeyDown(SDLK_RETURN);
                pending_key = SDLK_RETURN;
                pending_at = now_ms() + 150;
            }
            if (cur_key[BTN_SELECT] && !prev_key[BTN_SELECT] && p_KeyDown) {
                p_KeyDown(SDLK_BACKSPACE);
                pending_key = SDLK_BACKSPACE;
                pending_at = now_ms() + 150;
            }
            memcpy(prev_key, cur_key, sizeof(prev_key));
            return;
        }
    }

    if (cur_key[BTN_START] && !prev_key[BTN_START]) {
        if (wheel_open) set_open(false);
        /* The system menu (save / quit / settings) is key_save = "S".
           Text fields are handled by the overlay keyboard (Start = Enter). */
        push_key("S");
    }

    if (!wheel_open) {
        if (ml > 0.55f * 0.55f && ml >= mr) {
            active_wheel = 0;
            selection = stick_dir(lx, ly);
            if (selection >= 0) set_open(true);
        } else if (mr > 0.55f * 0.55f) {
            active_wheel = 1;
            selection = stick_dir(rx, ry);
            if (selection >= 0) set_open(true);
        }
    } else {
        if (r1 && !prev_key[BTN_TR]) push_key(direct[active_wheel][0].key);
        if (l2 && !prev_key[BTN_TL2]) push_key(direct[active_wheel][1].key);
        if (r2 && !prev_key[BTN_TR2]) push_key(direct[active_wheel][2].key);

        if (active_wheel == 0 && mr > 0.60f * 0.60f && mr > ml + 0.20f) {
            active_wheel = 1;
            selection = stick_dir(rx, ry);
        } else if (active_wheel == 1 && ml > 0.60f * 0.60f && ml > mr + 0.20f) {
            active_wheel = 0;
            selection = stick_dir(lx, ly);
        } else {
            float x = (active_wheel == 0) ? lx : rx;
            float yv = (active_wheel == 0) ? ly : ry;
            if (x * x + yv * yv > 0.35f * 0.35f) {
                int d = stick_dir(x, yv);
                if (d >= 0) selection = d;
            }
        }

        if (y && !(prev_key[BTN_X] || prev_key[BTN_Y])) {
            if (selection >= 0 && selection < 8) push_key(wheel[active_wheel][selection].key);
            set_open(false);
        } else if (b && !prev_key[BTN_A]) {
            set_open(false);
        }
    }

    if (!wheel_open && suppress_until && now_ms() >= suppress_until) {
        suppress_until = 0;
        if (p_SetRadial) p_SetRadial(0);
    }

    memcpy(prev_key, cur_key, sizeof(prev_key));
}

static void draw_wheel(int w)
{
    const char *mode = getenv("ELONA_MODE");
    bool hi = (mode && atoi(mode) >= 800);
    const float cx = hi ? 400.0f : 320.0f;
    const float cy = hi ? 300.0f : 262.0f;
    const float R  = hi ? 190.0f : 150.0f;

    const char *title = (w == 0) ? "左摇杆轮盘" : "右摇杆轮盘";
    float tw = text_bmp_width(title);
    draw_text_bmp(title, cx - tw / 2, hi ? 24.0f : 30.0f, 255, 255, 255);

    for (int i = 0; i < 8; i++) {
        float a = -3.14159265358979323846f / 2.0f + (float)i * 3.14159265358979323846f / 4.0f;
        char line[96];
        snprintf(line, sizeof(line), "%s %s", wheel[w][i].label, wheel[w][i].key);
        float lw = text_bmp_width(line);
        float x = cx + cosf(a) * R - lw / 2.0f;
        float y = cy + sinf(a) * R - 10.0f;
        if (i == selection) draw_text_bmp(line, x, y, 255, 220, 60);
        else draw_text_bmp(line, x, y, 255, 255, 255);
    }

    {
        const char *l1 = "旋转摇杆选择";
        float w1 = text_bmp_width(l1);
        draw_text_bmp(l1, cx - w1 / 2, cy - 30, 255, 255, 255);
    }

    /* footer: confirm/back/menu + the three direct shortcut keys */
    {
        const char *f1 = "Y 确认    B 返回    Start 菜单";
        float w1 = text_bmp_width(f1);
        float y1 = hi ? 544.0f : 430.0f;
        draw_text_bmp(f1, cx - w1 / 2, y1, 255, 255, 255);

        const char *btns[3] = { "R1", "L2", "R2" };
        char groups[3][128];
        float gw[3], total = 0.0f;
        for (int i = 0; i < 3; i++) {
            snprintf(groups[i], sizeof(groups[i]), "%s %s", direct[w][i].label, direct[w][i].key);
            gw[i] = text_bmp_width(btns[i]) + 6.0f + text_bmp_width(groups[i]);
            total += gw[i] + (i < 2 ? 30.0f : 0.0f);
        }
        float x = cx - total / 2.0f;
        float y2 = hi ? 570.0f : 454.0f;
        for (int i = 0; i < 3; i++) {
            draw_text_bmp(btns[i], x, y2, 220, 220, 220);
            x += text_bmp_width(btns[i]) + 6.0f;
            draw_text_bmp(groups[i], x, y2, 220, 220, 220);
            x += text_bmp_width(groups[i]) + 30.0f;
        }
    }
}


static void kbd_move(int dr, int dc)
{
    if (dr < 0) {
        if (kbd_row > 0) kbd_row--;
    } else if (dr > 0) {
        if (kbd_row < 4) kbd_row++;
    }
    int len = (kbd_row < 4) ? (int)strlen(kbd_shift ? kbd_upper[kbd_row] : kbd_lower[kbd_row]) : 7;
    if (dc) {
        kbd_col += dc;
        if (kbd_col < 0) kbd_col = len - 1;
        if (kbd_col >= len) kbd_col = 0;
    } else if (kbd_col >= len) {
        kbd_col = len - 1;
    }
}

static void kbd_press(void)
{
    if (kbd_row < 4) {
        const char *row = kbd_shift ? kbd_upper[kbd_row] : kbd_lower[kbd_row];
        int len = (int)strlen(row);
        if (kbd_col >= 0 && kbd_col < len) {
            char t[2] = { row[kbd_col], 0 };
            if (p_PushText) { native_push_text(t); char b[40]; snprintf(b, sizeof(b), "[radial] kbd type %c\n", t[0]); logmsg(b); }
        }
        return;
    }
    switch (kbd_col) {
    case 0: kbd_shift = !kbd_shift; break;
    case 1: if (p_PushText) native_push_text(" "); break;
    case 2: if (p_KeyDown && p_KeyUp) { p_KeyDown(SDLK_RETURN); pending_key = SDLK_RETURN; pending_at = now_ms() + 150; } break;
    case 3:
        close_kbd();
        if (p_KeyDown && p_KeyUp) { p_KeyDown(SDLK_ESCAPE); pending_key = SDLK_ESCAPE; pending_at = now_ms() + 150; }
        break;
    case 4: if (p_KeyDown && p_KeyUp) { p_KeyDown(SDLK_TAB); pending_key = SDLK_TAB; pending_at = now_ms() + 150; } break;
    case 5: if (p_KeyDown && p_KeyUp) { p_KeyDown(SDLK_BACKSPACE); pending_key = SDLK_BACKSPACE; pending_at = now_ms() + 150; } break;
    default: close_kbd(); break;
    }
}

static void draw_keyboard(void)
{
    const char *mode = getenv("ELONA_MODE");
    bool hi = (mode && atoi(mode) >= 800);
    float s = hi ? 1.25f : 1.0f;
    float cx = hi ? 400.0f : 320.0f;

    ov_rect(0, 0, 800, 600, 0, 0, 0, 150);

    const char *title = "虚拟键盘";
    float tw = text_bmp_width(title);
    draw_text_bmp(title, cx - tw / 2, 26 * s, 255, 255, 255);

    for (int r = 0; r < 4; r++) {
        const char *row = kbd_shift ? kbd_upper[r] : kbd_lower[r];
        int len = (int)strlen(row);
        float cell = 30 * s;
        float x0 = cx - (len * cell) / 2;
        float y = (90 + r * 46) * s;
        for (int i = 0; i < len; i++) {
            char ch[2] = { row[i], 0 };
            float w = text_bmp_width(ch);
            float x = x0 + i * cell + (cell - w) / 2;
            if (kbd_row == r && kbd_col == i) {
                ov_rect(x - 4 * s, y - 4 * s, w + 8 * s, 28 * s, 255, 220, 60, 210);
                draw_text_bmp(ch, x, y, 0, 0, 0);
            } else {
                draw_text_bmp(ch, x, y, 255, 255, 255);
            }
        }
    }

    {
        float y = (90 + 4 * 46) * s;
        float cell = 86 * s;
        float x0 = cx - (7 * cell) / 2;
        for (int i = 0; i < 7; i++) {
            float w = text_bmp_width(kbd_actions[i]);
            float x = x0 + i * cell + (cell - w) / 2;
            if (kbd_row == 4 && kbd_col == i) {
                ov_rect(x - 4 * s, y - 4 * s, w + 8 * s, 28 * s, 255, 220, 60, 210);
                draw_text_bmp(kbd_actions[i], x, y, 0, 0, 0);
            } else {
                draw_text_bmp(kbd_actions[i], x, y, 220, 220, 220);
            }
        }
    }

    {
        const char *hint = "Y 输入    B 关闭    Start 确认    Select 删除";
        float w = text_bmp_width(hint);
        draw_text_bmp(hint, cx - w / 2, (90 + 5 * 46 + 8) * s, 200, 200, 200);
    }
}

void elona_native_render(void *renderer)
{
    (void)renderer;
    if (!ov_begin || !ov_rect || !ov_text || !ov_end) return;
    bool forced = access("/tmp/radial_show", F_OK) == 0;
    if (!wheel_open && !kbd_open && !forced) return;
    if (forced && selection < 0) selection = 0;

    ov_begin();
    if (kbd_open) {
        draw_keyboard();
    } else {
        ov_rect(0, 0, 800, 600, 0, 0, 0, 60);
        draw_wheel(active_wheel);
    }
    ov_end();
}

static void load_sdl(void)
{
    void *h = dlopen("libSDL3.so.0", RTLD_NOW | RTLD_NOLOAD);
    if (!h) h = dlopen("libSDL3.so", RTLD_NOW | RTLD_NOLOAD);
    if (!h) h = dlopen("/mnt/sdcard/App/Elona/lib/libSDL3.so", RTLD_NOW | RTLD_NOLOAD);
    if (!h) h = dlopen("/mnt/SDCARD/App/Elona/lib/libSDL3.so", RTLD_NOW | RTLD_NOLOAD);
    if (!h) h = dlopen("/mnt/SDCARD/App/Elona/lib/libSDL3.so.0", RTLD_NOW | RTLD_NOLOAD);
    if (!h) h = dlopen("/mnt/sdcard/App/Elona/lib/libSDL3.so.0", RTLD_NOW | RTLD_NOLOAD);
    if (!h) {
        logmsg("[radial] libSDL3 not found\n");
        return;
    }
    p_SDL_PushEvent = dlsym(h, "SDL_PushEvent");
    p_SDL_GetScancodeFromKey = dlsym(h, "SDL_GetScancodeFromKey");
    p_SetRadial = dlsym(h, "SDL_MiyooSetRadialActive");
    p_KeyDown = dlsym(h, "SDL_MiyooKeyDown");
    p_KeyUp = dlsym(h, "SDL_MiyooKeyUp");
    p_VBtn = (void (*)(int, int))dlsym(h, "SDL_MiyooSetVirtualButton");
    p_TextActive = (int (*)(void))dlsym(h, "SDL_MiyooTextInputActive");
    p_OSKOpen = (int (*)(void))dlsym(h, "SDL_OSK_IsOpen");
    p_PushText = (PushTextFn)dlsym(RTLD_DEFAULT, "_ZN8platform15input_push_textERKNSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEE");
    if (!p_PushText) {
        void *mh = dlopen("libmain.so", RTLD_NOW | RTLD_NOLOAD);
        if (!mh) mh = dlopen("/mnt/sdcard/App/Elona/lib/libmain.so", RTLD_NOW | RTLD_NOLOAD);
        if (mh) p_PushText = (PushTextFn)dlsym(mh, "_ZN8platform15input_push_textERKNSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEE");
    }
    {
        void *mh = dlopen("libmain.so", RTLD_NOW | RTLD_NOLOAD);
        if (!mh) mh = dlopen("/mnt/sdcard/App/Elona/lib/libmain.so", RTLD_NOW | RTLD_NOLOAD);
        if (!mh) mh = dlopen("/mnt/SDCARD/App/Elona/lib/libmain.so", RTLD_NOW | RTLD_NOLOAD);
        if (mh) p_ReqQuit = (void (*)(void))dlsym(mh, "_ZN8platform12request_quitEv");
        if (p_ReqQuit) logmsg("[radial] request_quit ok\n"); else logmsg("[radial] request_quit missing\n");
    }
    p_PushKey = (PushKeyFn)dlsym(RTLD_DEFAULT, "_ZN8platform14input_push_keyERKNSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEE");
    if (!p_PushKey) {
        void *mh = dlopen("/mnt/sdcard/App/Elona/lib/libmain.so", RTLD_NOW | RTLD_NOLOAD);
        if (!mh) mh = dlopen("/mnt/SDCARD/App/Elona/lib/libmain.so", RTLD_NOW | RTLD_NOLOAD);
        if (!mh) mh = dlopen(NULL, RTLD_NOW);
        if (mh) p_PushKey = (PushKeyFn)dlsym(mh, "_ZN8platform14input_push_keyERKNSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEE");
    }
    if (p_PushKey) logmsg("[radial] native key push ok\n"); else logmsg("[radial] native key push missing\n");
    {
        char b[128];
        snprintf(b, sizeof(b), "[radial] ov begin=%p rect=%p text=%p end=%p\n", (void*)ov_begin, (void*)ov_rect, (void*)ov_text, (void*)ov_end);
        logmsg(b);
    }

    /* Hide the whole touch button layer (OK/ESC, the right-top icons and
       the empty quick-menu slot).  The overlay API used by the wheel is
       separate and keeps working. */
    {
        void *mh = dlopen("libmain.so", RTLD_NOW | RTLD_NOLOAD);
        if (!mh) mh = dlopen("/mnt/sdcard/App/Elona/lib/libmain.so", RTLD_NOW | RTLD_NOLOAD);
        if (!mh) mh = dlopen("/mnt/SDCARD/App/Elona/lib/libmain.so", RTLD_NOW | RTLD_NOLOAD);
        if (mh) {
            void (*sv)(bool) = (void (*)(bool))dlsym(mh, "_ZN8platform20touch_ui_set_visibleEb");
            if (sv) { sv(false); logmsg("[radial] touch layer hidden\n"); }
            else logmsg("[radial] touch visible fn missing\n");
        } else {
            logmsg("[radial] libmain handle missing\n");
        }
    }

    if (!p_SetRadial) logmsg("[radial] no radial flag export\n");
    else {
        char b[80];
        snprintf(b, sizeof(b), "[radial] sdl h=%p flag=%p\n", h, (void *)p_SetRadial);
        logmsg(b);
    }
}

int elona_native_init(void)
{
    void *h = dlopen("libmain.so", RTLD_NOW | RTLD_NOLOAD);
    if (!h) return 0;
    ov_begin = dlsym(h, "elona_overlay_begin");
    ov_rect = dlsym(h, "elona_overlay_rect");
    ov_text = dlsym(h, "elona_overlay_text");
    ov_text_width = dlsym(h, "elona_overlay_text_width");
    ov_end = dlsym(h, "elona_overlay_end");
    load_cfg();
    load_bmps();
    load_sdl();
    memset(cur_key, 0, sizeof(cur_key));
    memset(prev_key, 0, sizeof(prev_key));
    memset(cur_abs, 0, sizeof(cur_abs));
    logmsg("[radial] init done\n");
    return (ov_begin && ov_rect && ov_text && ov_end) ? 4 : 0;
}
