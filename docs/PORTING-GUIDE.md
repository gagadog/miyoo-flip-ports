# Miyoo Flip 通用移植指南（以 Elona Plus 2.335 为例）

本文把这次把 Android APK 游戏《Elona Plus 2.335》移植到 Miyoo Flip（RK3566 / KMSDRM / 无触摸屏）的过程、踩坑和可复用做法整理成一份通用 Ports 指南。
目标：下一次移植别的 Android/HSP/SDL 游戏时，可以直接照抄思路和代码片段。

---

## 0. 一页速查清单

新游戏移植时按顺序检查：

1. **拆 APK**：拿到 `lib/arm64-v8a/*.so` 和 `assets/`。
2. **确认 ABI**：是 bionic（Android）还是 glibc；bionic 需要 shim。
3. **先跑起来**：用 shim + 原生 SDL3 把游戏跑到主界面，再谈功能。
4. **SDL3 自编**：KMSDRM + GLES + evdev + ALSA，关掉不需要的后端。
5. **输入**：先确认游戏读的是 SDL 事件、键盘状态还是手柄状态。
6. **UI**：优先用游戏自己的 overlay/插件 API，不要用 SDL 叠加层。
7. **字体**：bionic 的 SDL3_ttf 在 glibc 下可能崩，必要时自己编 glibc 版。
8. **音频**：别用 `SDL_AUDIODRIVER=dummy`；确认 PCM 状态 RUNNING。
9. **分辨率**：窗口尺寸 + 逻辑分辨率要分开处理。
10. **打包**：排除存档/日志/用户数据；文件名尽量 ASCII。
11. **测试**：截图钩子 + 强制 UI 状态 + 日志，别靠“应该可以”。

---

## 1. 环境与工具链

本项目使用：

- 设备：Miyoo Flip，aarch64 RK3566，640x480 面板，无触摸屏
- 系统：stock Linux，KMSDRM，MainUI 前台
- 工具链：`/home/wang/miyoo-local/aarch64-rk3566/bin/aarch64-buildroot-linux-gnu-gcc`
- sysroot：`/home/wang/miyoo-local/miyoo355_sdk_release/staging`
- SDL3 源码：`/home/wang/sdl-src`（3.4.16）
- SDL3 安装前缀：`/home/wang/sdl3-install`
- 设备 app 根目录：`/mnt/sdcard/App/Elona`（`/mnt/SDCARD` 是软链）

通用建议：

- 所有交叉编译统一用一份 toolchain file，避免路径漂移。
- sysroot 里缺头文件时，先找同版本源码，不要硬改系统头。
- 设备上的 `pkill -f` 不可靠，杀进程统一用 `ps` + `awk` + `kill -9`。

---

## 2. 拆 APK 与判断 ABI

```bash
unzip game.apk -d game_apk
ls game_apk/lib/arm64-v8a/
ls game_apk/assets/
```

判断 bionic：

```bash
readelf -d libmain.so | grep NEEDED
# 常见：libc.so, libm.so, libdl.so, liblog.so, libc++_shared.so / c++_static
```

如果 NEEDED 是 `libc.so` 且带 Android 版本符号（LIBC、LIBM 等），就是 bionic。
Linux glibc 不能直接加载，需要：

- bionic→glibc shim（本项目已有：`libc.so`、`libm.so`、`libdl.so`、`liblog.so`）
- 或者用 Android NDK 编译的兼容层

shim 需要处理的关键点：

- `pthread_attr_setstacksize`（游戏常要求 64MB 栈）
- `setjmp/longjmp`
- `__system_property_get`
- 版本化符号（`free@LIBC` 等）
- 文件路径（`/mnt/SDCARD` 软链）

本项目还遇到：

- **bionic ELF 的 version script 会导致 glibc 加载失败**（`undefined symbol: free, version LIBC`）。
  解决：对第三方 `.so` 做 version 段修补（项目里的 `patch_versym.py` 思路），或直接自己编 glibc 版。

---

## 3. 原生 SDL3（KMSDRM + GLES + evdev + ALSA）

### 3.1 CMake 关键选项

```bash
cmake -S sdl-src -B build-sdl3c \
  -DCMAKE_TOOLCHAIN_FILE=toolchain-miyoo.cmake \
  -DCMAKE_BUILD_TYPE=Release \
  -DSDL_KMSDRM=ON -DSDL_KMSDRM_SHARED=ON \
  -DSDL_OPENGLES=ON -DSDL_OPENGL=OFF \
  -DSDL_ALSA=ON -DSDL_ALSA_SHARED=ON \
  -DSDL_PULSEAUDIO=OFF -DSDL_JACK=OFF -DSDL_SNDIO=OFF \
  -DSDL_DBUS=OFF -DSDL_LIBUDEV=OFF -DSDL_VULKAN=OFF \
  -DSDL_X11=OFF -DSDL_WAYLAND=OFF \
  -DSDL_TESTS=OFF -DSDL_EXAMPLES=OFF \
  -DCMAKE_INSTALL_PREFIX=/home/wang/sdl3-install
```

### 3.2 一定要开 ALSA

这次最大的“没声音”坑：一开始为了省事写了 `-DSDL_ALSA=OFF`，结果 SDL 只剩 dummy 音频驱动。
游戏能跑但永远静音。

检查：

```bash
grep SDL_AUDIO_DRIVER_ALSA build/include-config-release/build_config/SDL_build_config.h
```

运行：

```bash
export SDL_AUDIODRIVER=alsa
```

验证设备真的在出声：

```bash
cat /proc/asound/card0/pcm0p/sub0/status
# state: RUNNING，hw_ptr 在增长
```

### 3.3 evdev 键盘

Miyoo 的 MENU 键是 GPIO 键盘上的 `KEY_ESC`，在 `/dev/input/event0`。
如果 SDL 只认手柄、不认这个键，可以显式指定：

```bash
export SDL_EVDEV_DEVICES="2:/dev/input/event0"
```

格式是 `deviceclass:path`，class 2 = keyboard。

### 3.4 截图钩子（调试神器）

在 SDL 渲染路径里加：

- 读 `ELONA_SHOT` 环境变量指定输出 BMP
- 检测 `/tmp/elona_shot_req` 文件，存在就写一帧并删除

这样可以在设备上随时 `adb shell touch /tmp/elona_shot_req` 截图，不用改游戏。

---

## 4. 让游戏先跑起来

启动脚本最小骨架：

```sh
APP=/mnt/SDCARD/App/Elona
cd "$APP"
export HOME="$APP/home"
export ELONA_ROOT="$APP"
export LD_LIBRARY_PATH="$APP/lib"
export SDL_VIDEODRIVER=kmsdrm
export SDL_AUDIODRIVER=alsa
export SDL_EVDEV_DEVICES="2:/dev/input/event0"
./bin/elona >> "$APP/run.log" 2>&1
```

要点：

- `HOME` 指到 app 内，避免写到系统目录。
- `LD_LIBRARY_PATH` 指到自带 `lib`。
- 先跑主界面，再逐项修输入/字体/音频。
- 所有 stderr 重定向到 `run.log`，设备上直接 `grep`。

---

## 5. 输入模型：先判断游戏怎么读输入

同一个游戏可能同时用：

1. **SDL 事件**（`SDL_PollEvent` / `SDL_WaitEvent`）
2. **键盘状态**（`SDL_GetKeyboardState`）
3. **手柄状态**（`SDL_GetGamepadButton` / 轮询）
4. 游戏自己的文本输入队列（HSP 的 `input_push_key` / `input_push_text`）

### 5.1 排查方法

- `readelf -s libmain.so | grep SDL_GetKeyboardState` 看有没有
- `objdump -d` 找 `bl SDL_GetKeyboardState@plt` 的调用点
- 看调用点附近用的键表/偏移，判断是轮询还是事件

Elona 的结论：

- 移动/部分菜单：轮询 `SDL_GetKeyboardState`
- 手柄：轮询 `SDL_GetGamepadButton`
- 特殊键：SDL 事件 → 游戏内部 `input_push_key`
- 文本输入：`input_push_text`

### 5.2 注入按键的三种方式

**A. SDL 事件注入（`SDL_PushEvent`）**

```c
SDL_Event e; SDL_zero(e);
e.type = SDL_EVENT_KEY_DOWN;
e.key.scancode = SDL_GetScancodeFromKey(SDLK_w, &mod);
e.key.key = SDLK_w;
e.key.down = true;
SDL_PushEvent(&e);
```

优点：简单；缺点：某些游戏只看 `SDL_GetKeyboardState`，看不到。

**B. 状态注入（`SDL_SendKeyboardKeyAndKeycode`）**

```c
SDL_SendKeyboardKeyAndKeycode(0, SDL_GLOBAL_KEYBOARD_ID, 0, sc, keycode, true);
```

会同时更新事件队列和键盘状态，适合轮询型游戏。

**C. 游戏自己的输入队列（最可靠）**

Elona 导出了：

```
platform::input_push_key(std::string const&)
platform::input_push_text(std::string const&)
```

可以直接 `dlsym` 调用。

注意它用的是 **libc++ 的 `std::string` ABI**，不是 libstdc++。
短字符串（≤22 字节）的 24 字节对象布局：

```
byte 0      = len << 1   （最低位 0 表示 short）
byte 1..N   = 字符
剩余        = 0
```

代码片段：

```c
static void native_push_text(const char *s, void (*fn)(const void *))
{
    size_t n = strlen(s);
    if (n > 22) return;
    unsigned char buf[24] = {0};
    buf[0] = (unsigned char)(n << 1);
    memcpy(buf + 1, s, n);
    fn(buf);
}
```

> 这是本项目最关键的“钥匙”：轮盘选单、键盘输入都靠它。

### 5.3 手柄映射不要想当然

- 硬件可能是 Xbox 布局，但机器丝印是任天堂布局。
- 用 evdev 直接读最稳：`/dev/input/event5`（`MIYOO Player1`）。
- 确认按钮码：`getevent -lp /dev/input/event5`。
- 本机：`BTN_A/B/X/Y`、`BTN_TL/TR`、`BTN_SELECT`、`BTN_START`、`BTN_THUMBL/R`。

### 5.4 菜单键不一定是 ESC

Elona 这个 Android 版的“系统菜单（保存/退出/设置）”是 **`S`（key_save）**，不是 ESC。
按 ESC 只会提示“该按键尚未分配快捷键”。

通用教训：

- 不要按 PC 版习惯猜键位。
- 从 `assets/config.txt` 的 `key_*` 配置反推。
- 用截图/日志逐个试，别一次改一堆。

### 5.5 关闭 UI 后要留缓冲

关闭轮盘/键盘时，触发关闭的那个键（B/A）可能在同一帧被游戏再次读到。
做法：关闭后继续让游戏手柄保持中性 **300ms**，再恢复。

---

## 6. 叠加 UI：用游戏自己的 overlay，不要用 SDL

### 6.1 为什么

- SDL 的 render 叠加层在 KMSDRM/GLES 下经常“画了不持久”或被游戏下一帧覆盖。
- 游戏自己的 overlay API 和游戏同一渲染管线，稳定。

Elona 的插件 API：

```
elona_overlay_begin()
elona_overlay_rect(x, y, w, h, r, g, b, a)
elona_overlay_text(text, size, r, g, b, a, x, y)   // 不稳定，少用
elona_overlay_end()
elona_native_init/tick/render
```

### 6.2 文字用“预渲染点阵”而不是游戏文字接口

游戏文字接口在某些界面不出字/不稳定。
做法：

1. 在 PC 上用 PIL 把需要的字符串渲染成位图（中文 20px）。
2. 打包成自定义 bin（`RLB1` 格式：宽、高、UTF-8 文本、1bpp 像素）。
3. 插件里把每个像素用 `ov_rect` 画成 1x1 矩形。

优点：完全可控、中文没问题、不依赖游戏字体。
缺点：字符串要预先生成；新增文字要重新生成 bin。

### 6.3 分辨率适配

- 640x480：中心 (320, 262)，半径 150
- 800x600：中心 (400, 300)，半径 190
- 插件里读 `ELONA_MODE` 环境变量决定布局。

### 6.4 绘制顺序

`ov_rect` 是后画覆盖先画。先画半透明底，再画选中高亮，最后画文字。
文字如果先画会被底盖住。

---

## 7. 插件/Mod 架构

Elona 的 mod loader：

- `mods/<id>/manifest.txt`
- `mods/<id>/native/*.so` 同步到 `plugins/<id>/`
- `mods/enabled.txt` 控制启用
- 插件导出 `elona_native_init/tick/render`
- 插件日志走 stderr → `run.log`

通用做法：

- 插件只做“输入 + 叠加 UI”，不改游戏逻辑。
- 用 `dlsym` 拿游戏/SDL 的函数，失败要打日志。
- 所有调试开关用 `/tmp/xxx` 文件，方便 adb 触发。
- 插件里不要用 C++ 异常/libstdc++，用纯 C + libc++ ABI 手搓字符串最稳。

---

## 8. 启动器 / 前置菜单

启动器是一个独立 SDL 程序，显示设置，退出码决定是否启动游戏：

```sh
./bin/elona_launcher
if [ $? -ne 0 ]; then exit 1; fi
sleep 1
./bin/elona
```

要点：

- 启动器退出后 sleep 1s，等 KMSDRM 释放缓冲。
- 启动器用 gamepad 读键，注意启动瞬间的幽灵按键：前 400ms 忽略。
- 设置写 `elona.cfg`；语言/分辨率要同时写游戏的 `assets/config.txt`。
- 文字用预渲染图集（和插件一样），避免字体问题。

分辨率真正生效需要两件事：

1. 游戏 `windowW/windowH`（config.txt）
2. SDL 逻辑分辨率（`SDL_SetRenderLogicalPresentation` 覆盖为 800x600）
   → 启动脚本传 `ELONA_MODE=800`，SDL 里读环境变量覆盖。

---

## 9. 字体 / SDL3_ttf：这次最大的坑

### 9.1 现象

创建角色、选完种族/职业后闪退。
栈：

```
TTF_RenderText_Solid
platform::mes
elona::display_window2
elona::label_...
abort()
```

### 9.2 排查结论

- 原始 `libmain.so` 也崩 → 不是我们改的 libmain
- 640/800 都崩 → 不是分辨率
- 中/英都崩 → 不是翻译
- 换字体（cn.ttf / SimHei）都崩 → 不是字体文件
- 删存档也崩 → 不是存档

最终定位：**APK 里的 bionic `libSDL3_ttf.so` 在 glibc/shim 下渲染特定文本时 abort**。

### 9.3 解决：自己编 glibc 版 SDL3_ttf

```bash
git clone --depth 1 --branch release-3.2.2 \
  --recurse-submodules https://github.com/libsdl-org/SDL_ttf.git
```

交叉编译时两个坑：

1. **version script 检测失败**（CMake 的 try_compile 在交叉环境下误判）
   → 注释掉 `sdl_target_link_option_version_file(...)`
2. **HarfBuzz 需要 C++ 标准库头文件**，sysroot 没有 `cassert`
   → `-DSDLTTF_HARFBUZZ=OFF -DSDLTTF_PLUTOSVG=OFF`，只保留 FreeType（C）

配置：

```bash
cmake -S SDL_ttf -B build-ttf -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE=toolchain-miyoo.cmake \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_FIND_ROOT_PATH="$SYS;/home/wang/sdl3-install" \
  -DSDL3_DIR=/home/wang/sdl3-install/lib/cmake/SDL3 \
  -DSDLTTF_VENDORED=ON \
  -DSDLTTF_HARFBUZZ=OFF \
  -DSDLTTF_PLUTOSVG=OFF \
  -DSDLTTF_SAMPLES=OFF \
  -DCMAKE_INSTALL_PREFIX=/home/wang/ttf-install
```

替换 `app/lib/libSDL3_ttf.so` 后，创建角色不再闪退。

> 通用经验：APK 里的 bionic 第三方库（ttf/mixer/image）在 glibc 下都可能出问题。
> 能自己编就自己编，尤其是字体和混音。

---

## 10. 音频

- SDL3 必须开 ALSA（见 3.2）。
- 启动脚本 `SDL_AUDIODRIVER=alsa`。
- 验证：

```bash
aplay -l
cat /proc/asound/card0/pcm0p/sub0/status   # RUNNING
```

- 设备有 rk817（card0）和 HDMI（card1），默认走 card0。
- 如果没声音但 PCM 不是 RUNNING，检查 SDL 是否真的选了 ALSA：
  `SDL_AUDIODRIVER=alsa`，日志里看 audio driver。

---

## 11. 打包与分发

### 11.1 从设备打包，而不是本地半成品

本地 `app/` 可能缺资源（map/sound/font）。
最稳：从设备 `/mnt/sdcard/App/Elona` 打包，排除运行时数据。

排除项：

```
assets.lz4
assets/save
assets/user
assets/tmp
home
plugins
run.log
play.log
elona.cfg
radial.cfg
libmain.orig.so
```

### 11.2 非 ASCII 文件名

设备 assets 里有日文/中文文档文件名（説明書、更新履歴 等）。
`adb pull` 到 Windows 会报 `Illegal byte sequence`。

做法：

- 打包前把非 ASCII 文件名临时移走（文档类，游戏不需要）
- 或直接在设备上 tar 成流，再在本地解
- 最终包里的文件名尽量保持 ASCII

### 11.3 zip 文件名编码

- Windows 解压对 zip 里的 UTF-8 文件名支持不稳定。
- 说明文件用 ASCII 名（`INSTALL.txt`、`MANUAL.txt`），内容用 UTF-8 BOM。
- 压缩包名也尽量 ASCII：`Elona-Plus-2.335-Miyoo-Flip-test.zip`。

### 11.4 空目录

- `assets/save`、`assets/user`、`assets/tmp` 要保留空目录，游戏启动会用到。
- zip 里保留目录条目。

### 11.5 可执行位

FAT32 上通常整卡可执行，但打包时最好保留 `launch.sh`、`bin/*` 的可执行位（或确保挂载参数允许执行）。

---

## 12. 进程与退出

- MainUI 前台：`/usr/miyoo/bin/runmiyoo.sh` 启动。
- 游戏由 MainUI 调 `launch.sh`，退出后 runmiyoo 会回 MainUI。
- 调试时直接跑 `launch.sh` 不会有 MainUI 兜底，退出会黑屏。
- `pkill -f` 不可靠，统一：

```sh
ps | grep -v grep | grep '/bin/elona' | awk '{print $1}' | while read p; do kill -9 "$p"; done
```

### 12.1 gptokeyb 风格的强制退出

在游戏外跑一个 daemon，直接读 `/dev/input/event5`：

- 监听 `BTN_START + BTN_SELECT` 同时按住 700ms
- 扫描 `/proc/*/cmdline` 找到 `./bin/elona`
- `kill(pid, SIGKILL)`

优点：游戏卡死也能退，不依赖游戏事件循环。
注意：

- 启动后 1.5s 内不响应，且要求两个键都松开过一次，避免开机幽灵按键。
- 匹配 cmdline 时只匹配第一个参数，别把自己的 `elona_hotkey` 也匹配进去。
- 放在 `launch.sh` 里后台启动，游戏退出后 kill 掉 daemon。

---

## 13. 测试与调试方法

### 13.1 截图

- SDL 里加 `ELONA_SHOT` + `/tmp/elona_shot_req` 钩子。
- 设备上 `adb shell touch /tmp/elona_shot_req`，拉 `/tmp/shot.bmp` 转 PNG。

### 13.2 强制 UI 状态

插件里加调试文件：

- `/tmp/radial_show`：强制显示轮盘
- `/tmp/radial_wheel`：指定左/右轮盘
- `/tmp/radial_kbd`：开关虚拟键盘
- `/tmp/radial_key`：注入一个按键
- `/tmp/radial_start`：模拟 Start

这些开关让“没有实体按键也能测 UI”。

### 13.3 日志

- 插件全部 `write(2, ...)` 到 stderr。
- `run.log` 里搜 `[radial]`、`[sdl]`、`[fs]`。
- 崩溃栈里重点看 `libmain.so` / `libSDL3_ttf.so` / `libc.so` 的帧。

### 13.4 二分排查

这次定位 TTF 崩溃的顺序：

1. 换回原始 libmain → 还崩
2. 换分辨率 → 还崩
3. 换语言 → 还崩
4. 换字体 → 还崩
5. 删存档 → 还崩
6. 换 glibc SDL3_ttf → 好了

每一步只改一个变量，别同时改多个。

---

## 14. 虚拟键盘（这次的做法）

- 触发：`Select`（不要用 MENU/ESC，因为游戏自己要用 ESC 做确认）
- 绘制：游戏 overlay + 预渲染字符位图
- 布局：数字行、QWERTY 三行、底部 SHIFT/SPACE/ENTER/ESC/TAB/DEL/CLOSE
- 导航：D-pad / 摇杆
- 确认：Y（和轮盘一致）
- 返回：B（和轮盘一致）
- Start：回车
- Select：删除
- 输入：`platform::input_push_text`
- 回车/删除/Tab：`SDL_SendKeyboardKeyAndKeycode`
- 关闭：恢复游戏输入前留 300ms 缓冲

> 不要用 SDL 自带的 OSK：在 KMSDRM 下画不出来，还会抢 ESC。

---

## 15. 常见坑速查表

| 现象 | 原因 | 解决 |
|---|---|---|
| 没声音 | SDL 编译时 ALSA=OFF | 重编 SDL，`SDL_AUDIODRIVER=alsa` |
| 新建角色闪退 | bionic SDL3_ttf 在 shim 下 abort | 编 glibc 版 SDL3_ttf |
| Start 不开菜单 | 这个游戏菜单键是 `S` 不是 ESC | Start 注入 `S` |
| 注入按键没反应 | 游戏只看键盘状态，不看事件 | 用 `SDL_SendKeyboardKeyAndKeycode` 或 `input_push_key` |
| 轮盘文字不显示 | 游戏文字接口不稳定 | 预渲染点阵 + `ov_rect` |
| 关闭轮盘后人物乱动 | 关闭键被游戏再次读到 | 关闭后保持手柄中性 300ms |
| 触屏按钮还在 | 只改了 touchui.txt 不够 | 关掉 touch_ui_render / 调 set_visible |
| 800x600 没效果 | 只改了 elona.cfg | 同时改 config.txt windowW/H + ELONA_MODE |
| 解压文件名乱码 | zip 里 UTF-8 中文名 | 文件名用 ASCII |
| adb pull 报 Illegal byte sequence | 设备上有非 UTF-8 文件名 | 先移走/排除 |
| 强制退出无效 | 只发了 SDL_QUIT | 外部 daemon 直接 SIGKILL |
| 游戏被误杀 | daemon 匹配到自己 | 只匹配 `./bin/elona` 第一个参数 |
| 开机幽灵按键 | evdev 初始状态未读 | 打开后 drain + 1.5s 门限 |

---

## 16. 可复用代码片段

### 16.1 找手柄 event 节点

```c
FILE *f = fopen("/proc/bus/input/devices", "r");
// 找 N: Name="MIYOO Player1"
// 找 H: Handlers=... eventN
```

### 16.2 找游戏 PID

```c
// 只匹配 argv[0]
if (!strcmp(buf, "./bin/elona") ||
    !strcmp(buf, "/mnt/sdcard/App/Elona/bin/elona")) {
    pid = atoi(d_name);
}
```

### 16.3 libc++ 短字符串

```c
static void push_text(const char *s, void (*fn)(const void *))
{
    size_t n = strlen(s);
    if (n > 22) return;
    unsigned char buf[24] = {0};
    buf[0] = (unsigned char)(n << 1);
    memcpy(buf + 1, s, n);
    fn(buf);
}
```

### 16.4 关闭 UI 的缓冲

```c
static void close_ui(void)
{
    ui_open = false;
    suppress_until = now_ms() + 300;  // 300ms 内游戏手柄保持中性
}
```

### 16.5 截图钩子（伪代码）

```c
const char *shot = getenv("ELONA_SHOT");
if (shot && access("/tmp/elona_shot_req", F_OK) == 0) {
    unlink("/tmp/elona_shot_req");
    save_bmp(shot, pixels, w, h);
}
```

---

## 17. 新 Ports 检查清单

### 启动前

- [ ] APK 解包，确认 ABI（bionic/glibc）
- [ ] 准备 shim（如果 bionic）
- [ ] 自编 SDL3：KMSDRM + GLES + evdev + ALSA
- [ ] 启动脚本：HOME、LD_LIBRARY_PATH、SDL_VIDEODRIVER、SDL_AUDIODRIVER
- [ ] 日志重定向到 run.log

### 跑起来后

- [ ] 主界面能进
- [ ] 声音（PCM RUNNING）
- [ ] 键盘/手柄输入
- [ ] 菜单键（从 config 反推，不要猜 ESC）
- [ ] 新建角色/新游戏流程
- [ ] 存档/读档
- [ ] 退出/强制退出
- [ ] 分辨率切换
- [ ] 文字渲染（重点：bionic ttf）

### 发布前

- [ ] 排除存档/日志/用户数据
- [ ] 文件名 ASCII
- [ ] 说明文件 UTF-8 BOM
- [ ] 空目录保留
- [ ] 实机完整流程走一遍
- [ ] 设备恢复到 MainUI
- [ ] 包内文件大小/版本核对

---

## 18. 最后

这次移植最值钱的三条经验：

1. **先让游戏跑起来，再一项项修**，不要一开始就追求完美 UI。
2. **输入/字体/音频都要从“游戏实际怎么读”出发**，不要按 PC 版经验猜。
3. **每个结论都要有实机截图或日志支撑**，不要“应该可以”。

按这份流程，下一个 Android/SDL 游戏移植会快很多。
