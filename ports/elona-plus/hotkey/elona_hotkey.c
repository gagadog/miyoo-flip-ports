/*
  elona_hotkey - gptokeyb-style helper for Elona on Miyoo Flip.

  - creates a virtual keyboard (uinput) and maps Start -> ESC
  - kills the game when Start+Select are held together (~0.7s)
  It runs outside the game, so force-quit still works if the game is stuck.
*/
#define _GNU_SOURCE
#include <dirent.h>
#include <fcntl.h>
#include <linux/input.h>
#include <linux/uinput.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <time.h>
#include <unistd.h>

static long long now_ms(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (long long)ts.tv_sec * 1000 + ts.tv_nsec / 1000000;
}

static int find_pad(char *path, size_t cap)
{
    FILE *f = fopen("/proc/bus/input/devices", "r");
    if (!f) return -1;
    char line[512];
    int match = 0;
    char ev[32] = {0};
    while (fgets(line, sizeof(line), f)) {
        if (line[0] == '\n') {
            if (match && ev[0]) {
                snprintf(path, cap, "/dev/input/%s", ev);
                fclose(f);
                return 0;
            }
            match = 0; ev[0] = 0;
            continue;
        }
        if (!strncmp(line, "N: Name=", 8) && strstr(line, "MIYOO Player1")) match = 1;
        if (!strncmp(line, "H: Handlers=", 12)) {
            char *p = strstr(line, "event");
            if (p) sscanf(p, "%31s", ev);
        }
    }
    fclose(f);
    return -1;
}

static pid_t find_game(void)
{
    DIR *d = opendir("/proc");
    if (!d) return -1;
    struct dirent *e;
    pid_t best = -1;
    while ((e = readdir(d)) != NULL) {
        if (e->d_name[0] < '0' || e->d_name[0] > '9') continue;
        char p[64], buf[512];
        snprintf(p, sizeof(p), "/proc/%s/cmdline", e->d_name);
        int fd = open(p, O_RDONLY);
        if (fd < 0) continue;
        ssize_t n = read(fd, buf, sizeof(buf) - 1);
        close(fd);
        if (n <= 0) continue;
        buf[n] = 0;
        if (!strcmp(buf, "./bin/elona") ||
            !strcmp(buf, "/mnt/sdcard/App/Elona/bin/elona") ||
            !strcmp(buf, "/mnt/SDCARD/App/Elona/bin/elona")) {
            best = (pid_t)atoi(e->d_name);
        }
    }
    closedir(d);
    return best;
}

static int setup_uinput(char *evpath, size_t cap)
{
    int fd = open("/dev/uinput", O_WRONLY | O_NONBLOCK);
    if (fd < 0) return -1;
    ioctl(fd, UI_SET_EVBIT, EV_KEY);
    ioctl(fd, UI_SET_EVBIT, EV_SYN);
    ioctl(fd, UI_SET_KEYBIT, KEY_ESC);

    struct uinput_user_dev udev;
    memset(&udev, 0, sizeof(udev));
    snprintf(udev.name, sizeof(udev.name), "Elona Virtual Keyboard");
    udev.id.bustype = BUS_USB;
    udev.id.vendor = 0x1209;
    udev.id.product = 0x0001;
    udev.id.version = 1;
    if (write(fd, &udev, sizeof(udev)) != sizeof(udev)) { close(fd); return -1; }
    if (ioctl(fd, UI_DEV_CREATE) < 0) { close(fd); return -1; }
    usleep(300000);

    /* find the event node by name */
    DIR *d = opendir("/sys/class/input");
    if (!d) { close(fd); return -1; }
    struct dirent *e;
    while ((e = readdir(d)) != NULL) {
        if (strncmp(e->d_name, "event", 5)) continue;
        char np[256], nm[128] = {0};
        snprintf(np, sizeof(np), "/sys/class/input/%s/device/name", e->d_name);
        FILE *f = fopen(np, "r");
        if (!f) continue;
        if (fgets(nm, sizeof(nm), f)) {
            nm[strcspn(nm, "\n")] = 0;
        }
        fclose(f);
        if (!strcmp(nm, "Elona Virtual Keyboard")) {
            snprintf(evpath, cap, "/dev/input/%s", e->d_name);
            closedir(d);
            return fd;
        }
    }
    closedir(d);
    close(fd);
    return -1;
}

static void emit_key(int fd, int code, int down)
{
    struct input_event ev;
    memset(&ev, 0, sizeof(ev));
    ev.type = EV_KEY;
    ev.code = code;
    ev.value = down ? 1 : 0;
    write(fd, &ev, sizeof(ev));
    memset(&ev, 0, sizeof(ev));
    ev.type = EV_SYN;
    write(fd, &ev, sizeof(ev));
}

int main(int argc, char **argv)
{
    int test_esc = (argc > 1 && (!strcmp(argv[1], "--test-esc") || !strcmp(argv[1], "--esc-now")));

    if (argc > 1 && !strcmp(argv[1], "--kill-now")) {
        pid_t pid = find_game();
        if (pid > 0) { fprintf(stderr, "[hotkey] kill %d\n", pid); kill(pid, SIGKILL); return 0; }
        return 1;
    }

    char vpath[128] = {0};
    int ufd = setup_uinput(vpath, sizeof(vpath));
    if (ufd >= 0) {
        FILE *f = fopen("/tmp/elona_vkbd", "w");
        if (f) { fprintf(f, "%s\n", vpath); fclose(f); }
        fprintf(stderr, "[hotkey] virtual keyboard %s\n", vpath);
    } else {
        fprintf(stderr, "[hotkey] uinput unavailable\n");
    }

    if (test_esc) {
        sleep(20);
        if (ufd >= 0) {
            fprintf(stderr, "[hotkey] test ESC\n");
            emit_key(ufd, KEY_ESC, 1);
            usleep(60000);
            emit_key(ufd, KEY_ESC, 0);
        }
        sleep(3);
        return 0;
    }

    char path[128];
    if (find_pad(path, sizeof(path)) != 0) {
        fprintf(stderr, "[hotkey] gamepad not found\n");
        return 1;
    }
    int fd = open(path, O_RDONLY | O_NONBLOCK);
    if (fd < 0) { perror("open pad"); return 1; }
    fprintf(stderr, "[hotkey] watching %s\n", path);

    int start = 0, select = 0, start_prev = 0;
    long long since = 0;
    long long arm_at = now_ms() + 1500;
    int released = 0;
    struct input_event evs[64];
    for (;;) {
        usleep(8000);
        ssize_t n;
        while ((n = read(fd, evs, sizeof(evs))) > 0) {
            int cnt = (int)(n / (ssize_t)sizeof(evs[0]));
            for (int i = 0; i < cnt; i++) {
                if (evs[i].type != EV_KEY) continue;
                if (evs[i].code == BTN_START) start = evs[i].value;
                else if (evs[i].code == BTN_SELECT || evs[i].code == BTN_BACK) select = evs[i].value;
            }
        }

        start_prev = start;

        if (now_ms() < arm_at) {
            since = 0;
            continue;
        }
        if (!start && !select) released = 1;
        if (start && select && released) {
            if (!since) since = now_ms();
            else if (now_ms() - since > 700) {
                pid_t pid = find_game();
                fprintf(stderr, "[hotkey] quit combo -> kill %d\n", (int)pid);
                if (pid > 0) kill(pid, SIGKILL);
                return 0;
            }
        } else {
            since = 0;
        }
    }
}
