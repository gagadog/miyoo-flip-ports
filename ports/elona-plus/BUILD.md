# Elona Plus 2.335 通用 Ports 版 - 构建说明

本文档记录兼容包是怎么从基础 Miyoo Flip 包生成出来的，方便以后重做。

## 基础包

- 文件：`Elona-Plus-2.335-Miyoo-Flip-test.zip`
- SHA-256：`D49C6E9AA0E50BFB6D0AC64D9ACA76E89045903C1807E5666A95C819CE821D5C`
- 解包后：`Elona/`（AArch64，glibc ≤ 2.34）

## 产物

- `dist/Elona-Plus-2.335-Ports-aarch64.zip`
- 解压到各系统 `ports/` 目录：
  - `Elona Plus.sh`
  - `Elona Settings.sh`
  - `elona_plus/`

## 兼容层做了什么

1. `launch.sh`
   - 自动识别 Wayland / KMSDRM
   - Wayland 时使用 `compat/wayland/lib` 里的 SDL3
   - 设置 `HOME`、`LD_LIBRARY_PATH`、`ELONA_ROOT`
   - 处理 PortMaster `control.txt` / `gptokeyb`
   - 自动分辨率（640 / 800 / auto）
   - 为只有 `libGLESv2.so.2` 的系统创建私有 bare-name 链接/副本

2. `compat/bin/elona_launcher`
   - 原始 launcher 路径补丁：`/mnt/SDCARD/App/Elona` -> `/tmp/elona`
   - 增加第三个分辨率状态：640x480 -> 800x600 -> 自动 -> 640x480
   - `elona.cfg` 中 `resolution=0` 表示自动

3. `compat/launcher_labels.bmp`
   - 在原标签图基础上，每种语言插入一行「自动」标签
   - 每种语言由 14 行变成 15 行

4. `compat/wayland/lib/libSDL3.so*`
   - SDL 3.4.16，使用 Miyoo Buildroot AArch64 工具链重新编译
   - 视频后端：wayland + kmsdrm + offscreen + dummy
   - 音频后端：alsa + disk + dummy
   - 不依赖 libwayland/libxkbcommon 的硬链接（运行时 dlopen）
   - glibc 最高要求 2.34

## 重新生成 launcher

```bash
python Elona-Ports/src/patch_launcher_auto.py \
  _pkg/Elona-Flip/Elona/bin/elona_launcher \
  _pkg/Elona-Flip/Elona \
  Elona-Ports/src/compat/bin
```

产物：

- `src/compat/bin/elona_launcher`
- `src/compat/bin/launcher_labels.bmp`

这个脚本会校验原始指令字，基础包一变就会直接报错。

## 重新编译 Wayland SDL3

工具链：

```text
miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566/bin/aarch64-buildroot-linux-gnu-gcc
```

依赖：

- wayland 1.23.1
- wayland-protocols 1.45
- libxkbcommon 1.8.1（core，仅 Wayland 键盘需要）
- SDL 3.4.16

WSL 中构建步骤概要：

```bash
# wayland / wayland-protocols / libxkbcommon 交叉编译到 sysroot
# SDL 配置：
cmake -S SDL3-3.4.16 -B build \
  -DCMAKE_TOOLCHAIN_FILE=toolchain-aarch64.cmake \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX=/usr \
  -DSDL_SHARED=ON -DSDL_STATIC=OFF \
  -DSDL_WAYLAND=ON -DSDL_WAYLAND_LIBDECOR=OFF \
  -DSDL_KMSDRM=ON -DSDL_OFFSCREEN=ON -DSDL_DUMMYVIDEO=ON \
  -DSDL_X11=OFF -DSDL_VULKAN=OFF -DSDL_OPENGL=OFF -DSDL_OPENGLES=ON \
  -DSDL_RENDER_GPU=OFF -DSDL_RENDER_VULKAN=OFF \
  -DSDL_ALSA=ON -DSDL_PULSEAUDIO=OFF -DSDL_PIPEWIRE=OFF \
  -DSDL_LIBUDEV=ON -DSDL_HIDAPI=OFF \
  -DSDL_TESTS=OFF -DSDL_EXAMPLES=OFF
```

验证：

- `readelf -d`：只有 libc/libm 硬依赖
- `SDL_GetNumVideoDrivers()`：`wayland kmsdrm offscreen dummy evdev`
- `SDL_GetNumAudioDrivers()`：`alsa disk dummy`
- 与基础包 `libmain.so` / mixer / ttf 的 SDL 未定义符号全部匹配

## 组装

```text
build/
  Elona Plus.sh          (入口)
  Elona Settings.sh      (设置入口)
  README-Ports.txt
  elona_plus/
    基础包内容
    launch.sh            (兼容启动器)
    settings.sh
    launch-miyoo.sh      (原 Miyoo 启动脚本，保留参考)
    launcher_labels.bmp  (原图，保留)
    compat/bin/elona_launcher
    compat/launcher_labels.bmp
    compat/wayland/lib/libSDL3.so
    compat/wayland/lib/libSDL3.so.0
    licenses/
```

打包：

```bash
cd build
zip -r ../dist/Elona-Plus-2.335-Ports-aarch64.zip \
  'Elona Plus.sh' 'Elona Settings.sh' 'README-Ports.txt' elona_plus
```

## 已知限制

- 没有在真机上验证 Wayland 全屏、手柄映射；需要 ROCKNIX/ArkOS 实机反馈。
- 自动分辨率最高按 1920x1080 渲染（4K 屏先 1080p 再放大）。
- `elona_hotkey` 是 Miyoo 专用（只认 `MIYOO Player1`），Ports 版不使用。
- 如果系统没有 `libwayland-client.so.0` / `libxkbcommon.so.0`，Wayland 模式无法启动；
  KMSDRM 系统应走基础 SDL。
- exFAT/FAT 不保存 Unix 权限，启动脚本会尽量重新 `chmod +x`。

## 实机排查

日志：

```text
elona_plus/log.txt
elona_plus/run.log
```

强制后端：

```text
elona_plus/videodriver.txt   -> wayland / kmsdrm
elona_plus/audiodriver.txt   -> alsa / pulseaudio / dummy
elona_plus/resolution.txt    -> auto / 640 / 800
```
