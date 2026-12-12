# Elona+ 2.335 · 通用 Ports 移植

把 Windows 版 Elona+ 2.335 的数据目录，配一套 Linux/aarch64 的 SDL3 启动层，
跑在 Miyoo Flip 以及其他 Ports 系统上。

> Elona+ 是**免费软件**，但不是开源软件。游戏数据、图像、音乐仍受版权保护。
> 本仓库只提供启动脚本、兼容层和补丁脚本，**不提供游戏本体**。

## 目录

```text
ports/elona-plus/
├─ src/
│  ├─ launch.sh                 # 自动识别 Wayland / KMSDRM
│  ├─ Elona Plus 2.335.sh       # Ports 入口
│  ├─ Elona Settings.sh         # 分辨率/语言/按键设置
│  ├─ patch_launcher.py         # 改原始 launcher 的路径
│  ├─ patch_launcher_auto.py    # 自动分辨率版
│  ├─ patch_libmain.py          # libmain 兼容补丁
│  ├─ compat/game_hooks.c       # LD_PRELOAD：platform:: 导出
│  ├─ mods/radial/src/radial.c  # 环形菜单插件
│  ├─ build_radial.sh
│  └─ gen_radial_labels.py
├─ patch-r5/ apply.sh + PATCH.txt
├─ patch-r6/ apply.sh + PATCH.txt
├─ hotkey/ elona_hotkey.c + build_hotkey.sh
├─ BUILD.md
└─ PLAN.md
```

## 启动层做了什么

1. **显示自适应**
   - Wayland（ROCKNIX/Sway、Knulli 等）：用 `compat/wayland/lib` 里的 SDL3
   - KMSDRM（ArkOS、原厂 Flip）：直接走 SDL3 KMSDRM
   - 读取 `swaymsg` / `wlr-randr` / `xrandr` / DRM / fb0 的当前分辨率
   - 最高按 1920×1080 渲染，再放大到 1080p

2. **输入**
   - ABXY/摇杆走 SDL + PortMaster 的 controller mapping
   - 环形菜单（radial）用同一套映射
   - 菜单打开时把游戏输入屏蔽
   - `Start+Select` / `Guide+Start` 通过 gptokeyb 或 `elona_hotkey` 强退

3. **兼容**
   - 自动补 `libGLESv2.so` bare-name 缺失
   - 禁用首次启动的条款对话框（`title_dialog = 0`）
   - 原始 `elona_launcher` 的路径重写（`/mnt/SDCARD/App/Elona` → `/tmp/elona`）

## 构建

见 [BUILD.md](../../ports/elona-plus/BUILD.md)。要点：

- 用 Miyoo Flip SDK 的 aarch64 Buildroot gcc 编 SDL3（3.4.16）和两个 `.so`
- SDL3 要带 `wayland + kmsdrm + offscreen + dummy` 视频后端，
  `alsa + disk + dummy` 音频后端
- `libwayland` / `libxkbcommon` 运行时 `dlopen`，不要在编译期硬链

```sh
# 在 WSL / Linux 里
bash ports/elona-plus/src/build_radial.sh
bash ports/elona-plus/hotkey/build_hotkey.sh
```

## 安装

1. 自备 Elona+ 2.335 的完整 `elona_plus/` 目录。
2. 解压发布包，把 `elona_plus/` 放到 Ports 目录：

   ```text
   /storage/roms/ports/Elona Plus.sh
   /storage/roms/ports/Elona Settings.sh
   /storage/roms/ports/elona_plus/
   ```

3. 首次启动会问分辨率/语言/按键，之后可再跑 `Elona Settings.sh`。
4. 存档在 `elona_plus/assets/save/`，升级前先备份。

## 状态

- 代码、ELF 重定位、SDL 视频/音频、输入已在设备上验证。
- 中文字体和标签图在 QEMU 里冒烟测试过。
- **ROCKNIX / ArkOS 的实机覆盖还不完整**，欢迎反馈。
- 发布包 **不含** 游戏数据；需要你自备。

## 许可

启动脚本与补丁：MIT（本仓库）。
Elona / Elona+ 的游戏数据：作者 ano / Noa，保留所有权利。
