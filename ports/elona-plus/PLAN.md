# Elona Plus 2.335 通用 Ports 兼容计划

> 状态：**规划冻结，等待开工**。
> 本文件只做方案整理，尚未修改基础包，也尚未生成最终兼容包。
>
> 基础包（唯一基准，不再更换）：
>
> - 文件：`Elona-Plus-2.335-Miyoo-Flip-test.zip`
> - 大小：246,844,178 字节
> - SHA-256：`D49C6E9AA0E50BFB6D0AC64D9ACA76E89045903C1807E5666A95C819CE821D5C`
> - 解包目录：`_pkg/Elona-Flip/`（仅用于分析，不作为交付物）

---

## 1. 目标

在**完全不改 Miyoo Flip 基础包**的前提下，增加一层通用 Ports 兼容包：

- 主要目标：ROCKNIX
- 同时兼容：ArkOS / dArkOS / muOS / Knulli / AmberELEC / JELOS / UnofficialOS 等
  使用 `ports/` 目录的开源系统
- 架构：AArch64 + glibc
- 形式：可直接解压到对应系统的 `ports/` 目录运行
- 尽量符合 PortMaster 目录规范，方便以后提交或直接本地安装

一句话：

> **Miyoo 包保持原样；Ports 包 = 基础包 + 少量兼容文件 + 通用启动脚本。**

---

## 2. 现状勘查结论

| 项目 | 现状 | 对 Ports 的影响 |
|---|---|---|
| 可执行文件架构 | AArch64 / ELF64 / glibc | ROCKNIX、ArkOS 等主流 RK3566 设备可直接运行 |
| glibc 要求 | 最高 `GLIBC_2.34` | 老 ArkOS / dArkOS 也能覆盖 |
| 游戏主程序 | `bin/elona` + `lib/libmain.so` | 可复用 |
| SDL3 | 3.4.16，**只有 KMSDRM / offscreen / dummy 视频后端** | ROCKNIX 的 Sway/Wayland 下无法直接开窗 |
| 音频 | 新基础包已带 **ALSA + PulseAudio** | 比上一版好，Ports 下可直接用 |
| 渲染 | `libmain.so` 直接依赖 `libGLESv2.so` | 设备必须有 GLES2（RK3566 一般都有） |
| 启动脚本 | `launch.sh` 强制 `kmsdrm`，路径写死 `/mnt/SDCARD` | 不能直接用于 Ports |
| 设置界面 | `bin/elona_launcher`，内部路径写死 `/mnt/SDCARD/App/Elona` | 需要兼容处理或跳过 |
| 快捷键助手 | `bin/elona_hotkey` 只认 `MIYOO Player1`，并匹配 Miyoo 的进程命令行 | **不能用于通用 Ports** |
| 存档位置 | `assets/save/` | 可随 Ports 目录整体迁移 |
| 中文字体/UI | 已内置 | 保持原样 |

结论：

- ArkOS 这类 **KMSDRM** 系统：基础包本身大概率能跑，只缺路径/启动方式适配。
- ROCKNIX、Knulli 等 **Wayland/Sway** 系统：必须额外提供 **Wayland 版 SDL3**。
- `elona_hotkey` 在通用设备上会直接报 `gamepad not found`，需要由 PortMaster 的
  `gptokeyb` 或启动脚本替代它的“退出快捷键”职责。

---

## 3. 交付物结构

最终交付一个 zip，解压后直接得到：

```text
ports/
├── Elona Plus.sh                 # 用户点开的入口
└── Elona/
    ├── port.json                 # PortMaster 元数据
    ├── gameinfo.xml              # EmulationStation 元数据
    ├── README.md                 # Ports 安装/操作说明
    ├── screenshot.png            # 640x480
    ├── cover.png                 # 可选封面
    ├── launch.sh                 # 通用启动器（核心）
    ├── settings.sh               # 可选：打开原版设置界面
    ├── compat/
    │   ├── wayland/
    │   │   └── lib/
    │   │       ├── libSDL3.so
    │   │       └── libSDL3.so.0  # 带 Wayland 的 SDL3
    │   ├── bin/
    │   │   └── elona_launcher    # 路径兼容版（按需）
    │   └── elona.gptk            # 手柄映射（按需）
    ├── Elona/                    # 基础包原样拷入
    │   ├── bin/
    │   ├── lib/
    │   ├── assets/
    │   ├── mods/
    │   ├── home/
    │   ├── launch.sh             # 原 Miyoo 启动脚本保留，不直接使用
    │   ├── config.json
    │   └── ...
    ├── home/                     # Ports 专用 HOME（存档/配置隔离）
    ├── log.txt                   # 运行日志
    └── run.log                   # 兼容原日志
```

说明：

- 外层 `Elona Plus.sh` 只负责定位自身目录并调用 `Elona/launch.sh`。
- `Elona/` 下的基础文件与 Miyoo 包保持一致，兼容文件只**追加**，不覆盖基础包。
- 如果某系统要求“启动脚本名 = 目录名”，另外提供 `Elona.sh` 软链接/副本。

---

## 4. 技术方案

### 4.1 Wayland 版 SDL3（唯一需要重新编译的组件）

目标：让同一套游戏在 Sway/Wayland 和 KMSDRM 下都能启动。

构建内容：

- SDL 3.4.16（与基础包同版本，保证 ABI/符号完全匹配）
- 视频后端：`wayland` + `kmsdrm` + `offscreen` + `dummy`
- 音频后端：`alsa` + `pulseaudio`
- 渲染：OpenGL ES / EGL
- 不启用 X11、Vulkan、libdecor（减少依赖）
- 使用 Miyoo 的 Buildroot AArch64 工具链构建，保持 `GLIBC <= 2.34`

依赖库：

- Wayland 1.23.x：`libwayland-client/cursor/egl`
- wayland-protocols 1.45
- libxkbcommon 1.8.x（核心库即可，不启用 X11/Wayland 扩展）
- 系统已有的 `libEGL.so.1` / `libGLESv2.so.2` / `libasound.so.2`

运行时策略：

- **检测到 Wayland 合成器**（`WAYLAND_DISPLAY` 或 `XDG_RUNTIME_DIR` 下的
  `wayland-*` socket）：
  - `LD_LIBRARY_PATH` 优先指向 `compat/wayland/lib`
  - `SDL_VIDEODRIVER=wayland`
  - 不碰 DRM、不停止前端
- **没有 Wayland**：
  - 使用基础包自带 SDL3（KMSDRM）
  - `SDL_VIDEODRIVER=kmsdrm`
  - 适用于 ArkOS、dArkOS 等
- 音频不强制 `dummy`：
  - 默认让 SDL 自动选择 ALSA / PulseAudio
  - 提供 `audio.txt` 或环境变量可强制 `alsa` / `pulseaudio`

验收：

- `readelf -d` 确认无新增硬依赖（Wayland/ALSA/Pulse 均可用 dlopen 或系统自带）
- QEMU 冒烟测试：`SDL_GetNumVideoDrivers()` 能看到 `wayland`、`kmsdrm`
- 符号对比：基础包 `libmain.so` 所需的 SDL3 符号全部存在

### 4.2 通用启动脚本 `launch.sh`

职责：

1. 自动定位 `GAMEDIR`（脚本所在目录，不依赖绝对路径）
2. 识别系统/端口路径：
   - ROCKNIX：`/storage/roms/ports`、`/roms/ports`
   - ArkOS/dArkOS：`/roms/ports`、`/roms2/ports`
   - muOS：`/mnt/mmc/ROMS/Ports`
   - Knulli：`/userdata/roms/ports`
   - 兜底：脚本自身目录
3. 设置：
   - `HOME=$GAMEDIR/home`
   - `ELONA_ROOT` / `ELONA_EXT` / `ELONA_INT=$GAMEDIR/Elona`
   - `LD_LIBRARY_PATH=$ELONA_ROOT/lib`，Wayland 时再前置 compat 库
4. 显示/音频探测（见 4.1）
5. 日志：`$GAMEDIR/log.txt`、`$GAMEDIR/Elona/run.log`
6. 若存在 PortMaster `control.txt`：
   - source 它
   - 使用 `$GPTOKEYB` / `$GPTOKEYB2` 启动手柄映射
   - 使用 `$ESUDO`、`pm_platform_helper`、`pm_finish`
7. 若不存在 PortMaster：
   - 不依赖 `control.txt`，直接运行
   - 尝试 `gptokeyb`（PATH 中存在时）负责退出组合键
8. 退出时恢复终端、同步文件、返回正确退出码

### 4.3 设置界面

原 `elona_launcher` 是最完整的设置入口（分辨率、轮盘、语言），但路径写死。

方案 A（优先）：

- 复制一份 `elona_launcher` 到 `compat/bin/`
- 把字符串 `/mnt/SDCARD/App/Elona` 替换为较短的固定路径（如 `/tmp/elona`）
- 启动前创建 `/tmp/elona -> $GAMEDIR/Elona` 软链接
- 通过软链接读写 `assets/config.txt`、`radial.cfg`、`mods/enabled.txt`

方案 B（回退）：

- 默认直接进入游戏
- 另提供 `settings.sh` 用文本菜单修改：
  - 分辨率 640x480 / 800x600
  - 轮盘开关
  - 语言
- 不依赖二进制补丁

默认交付 A + B 都保留：主入口优先 A，A 失败自动回退 B/直接进游戏。

### 4.4 输入与快捷键

- 游戏本体已有 SDL 手柄支持（`joypad=1`），方向键、ABXY、双摇杆轮盘可复用。
- **不使用** `elona_hotkey`：
  - 它只认 `MIYOO Player1`
  - 它只匹配 Miyoo 的进程命令行
- 退出/菜单：
  - PortMaster 环境：用 `gptokeyb`，提供 `elona.gptk`
  - 非 PortMaster：若系统自带 `gptokeyb` 则使用，否则依赖游戏内 Start 菜单退出
  - `Elona Plus.sh` 本身不强制 kill 游戏，避免丢存档
- Start / Select：
  - 通过 `gptokeyb` 映射为 `ESC` / `Enter` 等键盘键（按实测调整）
  - 若某些设备手柄 GUID 不同，使用 PortMaster 的 `$sdl_controllerconfig`

### 4.5 显示与分辨率

- KMSDRM：沿用基础包行为，640x480 原生 / 800x600 缩放
- Wayland：
  - 默认全屏或接近全屏
  - 通过 `assets/config.txt` 的 `windowW/windowH/fullscreen` 控制
  - 首次启动时由设置界面写入；也可手动编辑
- 不对所有设备强制 800x600，避免性能和小屏问题。

### 4.6 存档与配置

- Ports 包的存档继续使用 `Elona/assets/save/`
- `HOME` 指向 `Elona/home`，避免污染系统 home
- 从 Miyoo 迁移：
  - 直接把旧 `assets/save` 拷到新包同名位置
  - `config.txt`、`radial.cfg` 可一并迁移
- 升级兼容包时不覆盖 `assets/save` 和用户配置

### 4.7 PortMaster 元数据

- `port.json`：
  - `arch: ["aarch64"]`
  - `rtr: true`（无外部 runtime）
  - 名称唯一：`elona_plus_2335` 或 `elonaplus`
- `gameinfo.xml`：
  - `path` 指向 `./Elona Plus.sh`
  - 中文名/简介沿用基础包
  - `image` 指向 `./Elona/cover.png`
- `screenshot.png`：640x480
- `README.md`：安装路径、操作、存档、日志、已知问题
- `licenses/`：SDL3(zlib)、Wayland(MIT)、xkbcommon(MIT)、Elona+ 原作者说明

---

## 5. 分阶段执行计划

### Phase 0：冻结与备份

- 固定基础包 SHA-256
- 不修改 `Elona-Plus-2.335-Miyoo-Flip-test.zip`
- 所有改动只发生在新的 `Elona-Ports/` 工作目录

### Phase 1：Wayland SDL3 构建（预计 30–60 分钟）

1. WSL 中准备交叉编译环境（Miyoo Buildroot AArch64 工具链）
2. 编译 Wayland / wayland-protocols / libxkbcommon
3. 编译 SDL 3.4.16（wayland + kmsdrm + alsa + pulse）
4. 校验 ABI、符号、glibc 版本
5. QEMU 冒烟测试视频/音频驱动列表
6. 产物放入 `compat/wayland/lib/`

### Phase 2：启动器与路径适配（预计 20–30 分钟）

1. 写通用 `launch.sh`
2. 写外层 `Elona Plus.sh`
3. 处理 `elona_launcher` 路径（补丁或回退）
4. 加入显示/音频探测与日志

### Phase 3：输入与退出（预计 20–30 分钟）

1. 编写 `elona.gptk` 初版
2. 接入 PortMaster `control.txt` / `gptokeyb`
3. 确认 Start/Select/退出行为
4. 非 PortMaster 环境的降级路径

### Phase 4：打包与元数据（预计 20–30 分钟）

1. 组装 `ports/Elona/`
2. 写 `port.json`、`gameinfo.xml`、`README.md`
3. 生成 640x480 截图/封面
4. 生成 zip
5. 编写各系统安装说明

### Phase 5：测试矩阵（预计 30–60 分钟，取决于设备）

至少覆盖：

- ROCKNIX（Sway/Wayland）—— 重点
- ArkOS / dArkOS（KMSDRM）
- muOS（如可测）
- Knulli（如可测）
- Miyoo Flip 原包回归（确认未受影响）

每项记录：

- 能否启动
- 画面方向/全屏/缩放
- 音频
- 手柄/摇杆轮盘
- 存档写入
- 退出是否正常

### Phase 6：交付

- `Elona-Plus-2.335-Ports-aarch64.zip`
- `README-Ports.txt`（中文，按系统分节）
- 变更说明：哪些文件是兼容层新增，基础包未改

---

## 6. 测试矩阵（详细）

| 系统 | 显示后端 | 预期路径 | 启动方式 | 重点 |
|---|---|---|---|---|
| ROCKNIX | Sway/Wayland | `/storage/roms/ports` | `ports/Elona Plus.sh` | Wayland SDL、全屏、音频 |
| ArkOS | KMSDRM | `/roms/ports` 或 `/roms2/ports` | 同上 | 基础 SDL、路径 |
| dArkOS | KMSDRM | `/roms/ports` | 同上 | 老 glibc、手柄 |
| muOS | KMSDRM/其他 | `/mnt/mmc/ROMS/Ports` | 同上 | 路径、权限 |
| Knulli | Wayland/KMS | `/userdata/roms/ports` | 同上 | Wayland/全屏 |
| AmberELEC | KMSDRM | `/roms/ports` | 同上 | 基础兼容 |
| Miyoo Flip | KMSDRM | `/mnt/SDCARD/App/Elona` | 原 `launch.sh` | 回归，不改原包 |

---

## 7. 风险与回退方案

| 风险 | 影响 | 回退 |
|---|---|---|
| Wayland SDL 在目标系统缺库 | 无法开窗 | 检测失败则用基础 KMSDRM；文档列出依赖 |
| 目标系统没有 `libGLESv2.so` | `libmain.so` 加载失败 | 提前检测并给出明确日志；不强行运行 |
| Wayland 全屏/缩放异常 | 画面小窗/拉伸 | 提供 `config.txt` 手动项；按设备写默认值 |
| 手柄 GUID 不识别 | 按键错位 | 使用 PortMaster `$sdl_controllerconfig` + `elona.gptk` |
| 前端不释放 DRM（KMSDRM） | 无法启动 | 该场景应走 Wayland；日志提示 |
| 启动器补丁失败 | 设置界面不可用 | 自动跳过，直接进游戏；`settings.sh` 兜底 |
| 只读根文件系统 | `/tmp/elona` 软链接失败 | 改用 `$GAMEDIR/.elona_root` 或跳过设置界面 |
| 强制退出丢存档 | 用户数据损失 | 不主动 kill；依赖游戏内保存 |

---

## 8. 明确不做的事

- 不修改、不覆盖用户提供的基础 Miyoo 包
- 不做 32 位 armhf / x86 版本
- 不内置任何商业游戏资源（基础包已包含的内容保持原样）
- 不停止/重启系统前端（避免 ROCKNIX 上把自己杀掉）
- 不修改系统全局配置、不写 `/usr`
- 不承诺所有 CFW 一次全过；以测试矩阵为准

---

## 9. 默认决策（醒来后无需再确认）

除非你另有要求，我按以下默认值执行：

1. 基础包保持原样，兼容文件全部放在 `Elona/compat/` 和 `ports/` 外层。
2. 主入口名：`Elona Plus.sh`，同时提供 `Elona.sh` 兼容副本。
3. 默认优先使用原版设置界面；失败则直接进游戏。
4. 默认不强制 800x600，使用基础包的 640x480 配置。
5. 默认不启用 `elona_hotkey`；用 `gptokeyb`/游戏内菜单处理退出。
6. 存档继续放 `Elona/assets/save/`，升级不覆盖。
7. 先交 ROCKNIX + ArkOS 可用的包，再补其他系统说明。

---

## 10. 当前进度

- [x] 固定基础包并记录 SHA-256
- [x] 解包分析目录结构、ELF 架构、glibc、SDL 后端
- [x] 确认 `elona_hotkey` 为 Miyoo 专用，不可直接复用
- [x] 确认基础 SDL3 无 Wayland，需要额外构建
- [x] WSL 交叉编译工具与构建环境可用性检查
- [x] Wayland 1.23.1、wayland-protocols 1.45、libxkbcommon 1.8.1 交叉编译
- [x] SDL 3.4.16（Wayland + KMSDRM + ALSA）交叉编译并验证符号
- [x] 通用启动脚本（自动后端、路径、自动分辨率）
- [x] 启动器第三个「自动」分辨率选项（二进制补丁 + 标签图）
- [x] Ports 包组装与 zip
- [ ] ROCKNIX / ArkOS 实机测试（需要设备反馈）

产物：

- `dist/Elona-Plus-2.335-Ports-aarch64.zip`
- `dist/Elona-Plus-2.335-Ports-aarch64.zip.sha256`
- 构建说明：`BUILD.md`

---

**备注：**

本文档是规划，不代表已经开工。等你睡醒确认或直接让我继续即可。
