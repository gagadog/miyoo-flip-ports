# Miyoo Flip 游戏移植集 · 思路 / 脚本 / 发布

[中文](README.md) | [English](README.en.md)

把近期在 **Miyoo Flip（RK3566，640×480，原厂系统）** 上做的游戏移植整理到一起：
移植笔记、构建与补丁脚本、启动外壳、可直接下载的“无游戏文件”发布包。

> **本仓库不包含任何游戏本体、APK、游戏素材、引擎库或反编译代码。**
> 想运行移植，必须自己购买/下载正版游戏，并按每个发布包里的
> `README-必读.txt` 自备文件。详见 [docs/BYO-FILES.md](docs/BYO-FILES.md)。

## 移植一览：源码 → 发布

**除 bit Dungeon II（仅可行性研究）外，其余移植均可玩。**
其中 **Game Dev Story 仍有部分 UI/文字问题**，其他（含 Dungeon Squad）正常。

| 游戏 | 版本 / 引擎 | 状态 | 源码 | 发布包（不含游戏） | 需要自备 |
|---|---|---|---|---|---|
| **Dungeon Maker** 地牢制造者 | 1.11.32 · Unity 2021.3 IL2CPP | ✅ 可玩 | [`ports/dungeon-maker`](ports/dungeon-maker) | [dungeon-maker-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/dungeon-maker-v0.1.0) · [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/dungeon-maker-v0.1.0/dungeon-maker-skeleton-v0.1.0.zip) | 正版 APK + `ua_host64` |
| **Dungeon Squad** 地牢小队 | 1.08.12 · Unity 2021.3 IL2CPP | ✅ 可玩 | [`ports/dungeon-squad`](ports/dungeon-squad) | [dungeon-squad-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/dungeon-squad-v0.1.0) · [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/dungeon-squad-v0.1.0/dungeon-squad-skeleton-v0.1.0.zip) | 正版 APK + `ua_host64` |
| **Dungeon Village 2** 冒险村物语2 | 1.2.6 EN / 1.6.0 CN · Unity 2018.4 / 2022.3 | ✅ 可玩 | [`ports/kairosoft/dungeon-village-2`](ports/kairosoft/dungeon-village-2) | [dungeon-village-2-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/dungeon-village-2-v0.1.0) · [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/dungeon-village-2-v0.1.0/dungeon-village-2-skeleton-v0.1.0.zip) | 正版 APK + `ua_host64` + CJK 字体 |
| **Game Dev Story** 游戏发展国 | 2.0.9 CN / 2.6.9 / 2.7.2 · Unity 2018.4 / 2022.3 | ✅ 可玩（部分 UI/文字有问题） | [`ports/kairosoft/game-dev-story`](ports/kairosoft/game-dev-story) | [game-dev-story-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/game-dev-story-v0.1.0) · [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/game-dev-story-v0.1.0/game-dev-story-skeleton-v0.1.0.zip) | 正版 APK + `ua_host64` + CJK 字体 |
| **Beastie Bay / 开拓神秘岛** | 2.3.4 EN / 2.3.7 CN · Unity 2021.3 / 2022.3 | ✅ 可玩 | [`ports/kairosoft/beastie-bay`](ports/kairosoft/beastie-bay) | [beastie-bay-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/beastie-bay-v0.1.0) · [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/beastie-bay-v0.1.0/beastie-bay-skeleton-v0.1.0.zip) | 正版 APK + `ua_host64` + CJK 字体 |
| **WorldBox** 世界盒子 | 0.51.4 · Unity 2022.3 Mono | ✅ 可玩 | [`ports/worldbox`](ports/worldbox) | [worldbox-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/worldbox-v0.1.0) · [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/worldbox-v0.1.0/worldbox-skeleton-v0.1.0.zip) | 正版 Mono APK + `ua_host64` |
| **Elona+** | 2.335 · SDL3 | ✅ 可玩 | [`ports/elona-plus`](ports/elona-plus) | [elona-plus-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/elona-plus-v0.1.0) · [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/elona-plus-v0.1.0/elona-plus-skeleton-v0.1.0.zip) | Elona+ 2.335（免费软件） |
| **仙剑奇侠传三** | OpenPAL3 · Rust / Vulkan | ✅ 可玩（持续完善） | [`ports/pal3`](ports/pal3) | [pal3-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/pal3-v0.1.0) · [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/pal3-v0.1.0/pal3-skeleton-v0.1.0.zip) | 正版 PAL3 数据 + Rust 工具链 |
| **bit Dungeon II** 比特地牢2 | 3.56 · Adobe AIR | 🧪 可行性研究（暂不可移植） | [`ports/bit-dungeon-2`](ports/bit-dungeon-2) | [bit-dungeon-2-v0.1.0-notes](https://github.com/gagadog/miyoo-flip-ports/releases/tag/bit-dungeon-2-v0.1.0-notes) · [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/bit-dungeon-2-v0.1.0-notes/bit-dungeon-2-notes-v0.1.0.zip) | Steam / Android 正版（仅研究） |

> 完整清单见 [docs/RELEASE-LIST.md](docs/RELEASE-LIST.md)。
> 详细移植笔记目前以中文为主，英文总览见 [README.en.md](README.en.md)。

## 发布包里有什么 / 没有什么

**有（都是我自己写的或可再分发的）：**

- `launch.sh`、`config.json`、`port.json`、`exitwatch.py`
- 构建 / 解包 / 重打包 / 补丁脚本（Python、Shell、汇编）
- 移植笔记、排错记录、操作说明
- MIT / CC BY-NC 许可证与第三方声明

**没有（永远不会放进仓库或 Release）：**

| 类别 | 例子 |
|---|---|
| 游戏 APK / 安装包 | `game.apk`、`work-original.apk`、各版本 APK |
| 游戏资源 | `assets/bin/Data/*`、`data.unity3d`、Addressables bundle、贴图、字体、音频 |
| 引擎 / 原生库 | `libil2cpp.so`、`libunity.so`、`libmain.so`、`libmonosgen-2.0.so`、`libCore.so` |
| 反编译产物 | Il2CppDumper 输出的 `.cs`、`dump.cs`、`global-metadata.dat` |
| 第三方运行时 | `ua_host64`（[portmaster-unity](https://github.com/wild1walker/portmaster-unity)，MIT）、Adobe AIR 运行时、Il2CppDumper 二进制 |
| 游戏图标 / 截图 | 任何来自游戏的 `icon.png`、`*.ppm`、`*.png` |

## 安装一个移植（通用流程）

1. 从上面的 Release 下载对应 `*-skeleton-*.zip`，解压到 SD 卡。
   原厂系统放 `/mnt/SDCARD/App/<Game>/`；Ports 系统放 `/roms/ports/` 等。
2. **自己购买正版**，从官方渠道取得 APK / 游戏数据。
3. 按发布包里的 `README-必读.txt`，把 APK 和 `ua_host64` 放到指定位置。
   `ua_host64` 的来源与构建见 [docs/UA-HOST.md](docs/UA-HOST.md)
   （上游 [wild1walker/portmaster-unity](https://github.com/wild1walker/portmaster-unity)，MIT）。
4. 在设备上补执行权限（exFAT 不保留权限）：

   ```sh
   chmod +x launch.sh bin/* 2>/dev/null
   ```

5. 从 App 列表 / Ports 菜单启动。日志在 `run.log`。

## 仓库结构

```text
miyoo-flip-ports/
├─ docs/
│  ├─ PORTING-GUIDE.md        # 从 APK 到 Ports 的完整思路（20 KB）
│  ├─ LEGAL.md                # 版权边界与下架流程
│  ├─ BYO-FILES.md            # 每个游戏要自备什么、去哪买
│  ├─ TOOLCHAIN.md            # 交叉编译 / 调试工具
│  ├─ UA-HOST.md              # ua_host64 来源（portmaster-unity, MIT）与构建
│  └─ ports/                  # 每个移植的详细记录
├─ ports/
│  ├─ dungeon-maker/          # 脚本 + 启动外壳（无游戏）
│  ├─ dungeon-squad/          # 可玩，保留完整排错记录
│  ├─ kairosoft/              # DV2 / Game Dev Story / Beastie Bay
│  ├─ worldbox/
│  ├─ elona-plus/
│  ├─ pal3/                   # OpenPAL3 的 my355 移植（GPL-3.0）
│  └─ bit-dungeon-2/          # 仅可行性报告
└─ tools/
   └─ make-release.ps1        # 打“无游戏”发布包
```

## 移植思路（浓缩版）

完整版见 [docs/PORTING-GUIDE.md](docs/PORTING-GUIDE.md)。

1. **判断引擎**：`libil2cpp.so` 大小 + `global-metadata.dat` → IL2CPP；
   `assets/bin/Data/Managed` + `libmonosgen-2.0.so` → Mono；`libCore.so` → Adobe AIR。
2. **APK 当只读资源包**：Unity 2021+ 需要完整 APK 才能读到 `assets/bin/Data`，
   所以 `game.apk` 要按 **store** 方式重打包；只解 `assets/` 会报
   “Not enough storage space…”。
3. **`lib/` 只用 APK 自带的那份**：不要把 glibc 的 Mono 塞进 bionic 游戏的 `lib/`；
   需要的是游戏自带的 `libil2cpp.so` 或 `libmonosgen-2.0.so`。
4. **写 `android_package.json`**：`source: apk`，填真实的 `version_name` /
   `target_sdk`；否则 Unity 会走错路径或卡在 LOADING。
5. **输入用 `UA_POINTER` / `UA_KEYMAP`**：触摸类游戏用左摇杆移光标、A 点击；
   纯按键游戏直接映射。
6. **退出用 evdev 守护**：`hotkey` 或 `exitwatch.py` 直接读手柄，游戏卡死也能
   Start+Select 强杀。
7. **先截图再猜**：`shot.req` / `/dev/fb0` 抓帧，确认是游戏画面还是系统加载页。

## 工具链

见 [docs/TOOLCHAIN.md](docs/TOOLCHAIN.md)。关键点：

- Miyoo Flip SDK 的 `aarch64-buildroot-linux-gnu-gcc`（glibc 2.35 左右）
- 静态链接小工具（hotkey）避免依赖设备库
- Unity 包用 [`ua_host64`](docs/UA-HOST.md) 跑，不要试图把 APK 的 bionic `.so` 直接当 glibc 用

## 许可

- 代码 / 脚本：**MIT**，见 [LICENSE](LICENSE)。
- 文档：**CC BY-NC 4.0**，见 [LICENSE-DOCS.md](LICENSE-DOCS.md)。
- `ports/pal3`：衍生自 [OpenPAL3](https://github.com/dontpanic92/OpenPAL3)，**GPL-3.0**，
  见该目录下的 `LICENSE-GPL-3.0.txt`。
- 第三方组件与商标：见 [NOTICE.md](NOTICE.md)。

## 免责声明

这是个人、非商业的兼容性移植记录，与 Miyoo、Kairosoft、GameCoaster、
Maxim Karpenko、ano / Elona+、Softstar / 大宇、Kinto Games 等权利人无任何关联。
所有游戏名称、商标、素材归各自权利人所有。**请购买正版。**

如果权利人认为某处内容不当，请开 issue 或按 [docs/LEGAL.md](docs/LEGAL.md)
提供信息，我会在确认后删除相关内容。
