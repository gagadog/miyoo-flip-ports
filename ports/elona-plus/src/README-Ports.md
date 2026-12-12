# Elona Plus 2.335 通用 Ports 版

这是给 **ROCKNIX / ArkOS / dArkOS / muOS / Knulli / AmberELEC / JELOS** 等
开源系统用的 Ports 兼容包。Miyoo Flip 原包保持原样，本包只增加启动和显示兼容层。

---

## 一、安装

### ROCKNIX

把压缩包里的内容解压到：

```text
/storage/roms/ports/
```

最终应得到：

```text
/storage/roms/ports/Elona Plus 2.335.sh
/storage/roms/ports/elona_plus/
```

### ArkOS / dArkOS

解压到：

```text
/roms/ports/
```

部分双卡 ArkOS 使用 `/roms2/ports/`，放其中一个即可。

### muOS

解压到：

```text
/mnt/mmc/ROMS/Ports/
```

### Knulli

解压到：

```text
/userdata/roms/ports/
```

### AmberELEC / JELOS / UnofficialOS

解压到：

```text
/roms/ports/
```

解压后在系统的 Ports / 端口列表里运行 **Elona Plus 2.335**。

> 如果系统只识别 `Elona.sh` 这种文件名，把 `Elona Plus 2.335.sh` 复制一份改名为
> `Elona.sh` 即可。

---

## 二、第一次启动

第一次启动会打开原版设置界面，可以设置：

- 分辨率：640x480（原生）/ 800x600（缩放）/ **自动（跟随当前屏幕）**
- 轮盘菜单：开 / 关
- 轮盘预设：默认 / 自定义
- 语言：中文 / English / 日本語

设置好选「开始游戏」即可。之后每次启动都会先进入这个前置菜单；
如果不想看菜单，可以在 `elona_plus/` 里新建一个空文件 `skip-launcher`。

想再次修改设置，重新运行 `Elona Plus 2.335.sh`，或直接运行：

```text
elona_plus/settings.sh
```

在 `elona_plus/` 里新建一个空文件 `skip-launcher` 可临时跳过设置界面。

---

## 三、操作

| 按键 | 功能 |
|---|---|
| 方向键 / 左摇杆 | 移动 / 选择 |
| A | 确定 |
| B | 取消 / 返回 |
| X / Y | 游戏内功能 |
| 左摇杆推开 | 打开左轮盘 |
| 右摇杆推开 | 打开右轮盘 |
| Start | 游戏内系统菜单（保存 / 退出 / 设置） |
| Select | 游戏内虚拟键盘（起名 / 输入文字） |
| 长按 Start+Select | PortMaster/gptokeyb 退出快捷键（若系统提供） |

轮盘打开时，底部 R1 / L2 / R2 是当前轮盘的直接快捷键。

> 不同设备的手柄 GUID 可能不同。PortMaster 环境会自动读取
> `$sdl_controllerconfig`；如果按键错位，请在 PortMaster 里重新配置手柄。

---

## 四、存档

存档位置：

```text
elona_plus/assets/save/
```

从 Miyoo Flip 版迁移：

1. 先备份旧存档
2. 把旧包的 `assets/save` 整个文件夹复制到新包的 `elona_plus/assets/save`
3. 需要的话同时复制 `assets/config.txt` 和 `radial.cfg`

升级兼容包时不要覆盖 `assets/save`。

---

## 五、日志与排查

运行日志：

```text
elona_plus/log.txt
```

游戏自己的日志：

```text
elona_plus/run.log
```

常见问题：

### 1. ROCKNIX 下黑屏 / 一闪而过

确认 `elona_plus/compat/wayland/lib/libSDL3.so.0` 存在，并且
`log.txt` 里有：

```text
video: wayland, using compat SDL3
```

如果系统没有 Wayland 合成器，会回退到 KMSDRM。

### 2. ArkOS 下提示 DRM / 无法打开显示

ArkOS 的前端需要释放 DRM。通过 Ports 菜单启动，不要在前端还占用屏幕时
从后台终端直接运行。

### 3. 没有声音

先确认系统音量不是 0。也可以在 `elona_plus/` 下新建：

```text
audiodriver.txt
```

内容写 `alsa`（推荐）或 `pulseaudio`（KMSDRM 模式的基础 SDL 支持；
Wayland 兼容 SDL 只带 ALSA，通常由 PipeWire 的 ALSA 兼容层接管）。

### 4. 画面不是全屏 / 比例不对

编辑：

```text
elona_plus/assets/config.txt
```

修改 `windowW` / `windowH`，或把 `fullscreen` 改为 `1`。

### 5. 自动分辨率

启动器里的「自动（跟随屏幕）」会读取当前输出分辨率：

- Wayland/Sway：`swaymsg` 或 `wlr-randr`
- X11：`xrandr`
- KMS/DRM：`/sys/class/drm/*/modes`
- 兜底：`/sys/class/graphics/fb0/virtual_size`

自动模式最高按 1920x1080 渲染，4K 屏会先渲染 1080p 再放大，避免 RK3566
负担过重。

也可以不用启动器，直接在 `elona_plus/` 下新建 `resolution.txt`：

```text
auto
```

或写 `640` / `800` 强制指定。

### 6. 想强制指定显示后端

在 `elona_plus/` 下新建：

```text
videodriver.txt
```

内容写 `wayland` 或 `kmsdrm`。

### 7. 只有 libGLESv2.so.2，没有 libGLESv2.so

启动脚本会自动在 `/tmp/elona-gl` 里创建私有链接/副本，不需要改系统。
如果日志里出现 `gl: using private bare-name symlinks`，说明这一步生效了。

---

## 六、目录说明

```text
Elona Plus 2.335.sh              入口脚本
elona_plus/                游戏与兼容文件
  bin/ lib/ assets/ mods/  原 Miyoo 基础包内容
  compat/wayland/lib/      带 Wayland 的 SDL3（仅 Wayland 时使用）
  compat/bin/elona_launcher 路径兼容版设置界面
  compat/launcher_labels.bmp 带「自动」选项的启动器标签图
  home/                    Ports 专用 HOME
  launch.sh                通用启动器
  settings.sh              打开设置界面
  log.txt                  启动日志
```

原 Miyoo 包的 `launch.sh`、`elona_hotkey` 等文件仍然保留，但不会被 Ports
入口使用。

---

## 七、说明

- 本包不包含任何额外商业资源，游戏内容来自你提供的 Miyoo Flip 基础包。
- Elona Plus 的版权归原作者及贡献者所有。
- SDL3 使用 zlib 许可证；Wayland 与 libxkbcommon 使用 MIT 许可证。
