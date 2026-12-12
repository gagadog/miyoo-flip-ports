# 自备文件清单（Buy Your Own）

[中文](BYO-FILES.md) | [English](BYO-FILES.en.md)

**所有发布包都不含游戏。** 下面按移植列出你需要自己准备的东西、
对应版本、以及从哪里合法取得。版本号很重要：脚本里的偏移/路径是按这些版本写的。

> 通用原则：先购买/下载 → 在自己的电脑上保留原始安装包 → 按发布包 README 解包。
> 不要使用“破解版”“内置修改器版”“整合包”，也不要再分发给别人。

## 0. 公共依赖

| 依赖 | 用途 | 获取 |
|---|---|---|
| `ua_host64` | 跑 Unity Android 游戏的 ARM64 Linux host（Dungeon Maker / Dungeon Squad / WorldBox / Kairosoft 系列） | [wild1walker/portmaster-unity](https://github.com/wild1walker/portmaster-unity)（MIT，Copyright (c) 2026 wild1walker）；自行构建，见 [UA-HOST.md](UA-HOST.md)；本仓库不附带 |
| Miyoo Flip SDK / aarch64 gcc | 交叉编译 `hotkey` 等小工具 | 设备 SDK / Buildroot 2022.11.3；见 [TOOLCHAIN.md](TOOLCHAIN.md) |
| PortMaster 手柄映射 | `gamecontrollerdb.txt` 等 | 设备上的 PortMaster 安装目录 |
| Python 3 | 跑 `*.py` 构建脚本 | 电脑端 |
| ADB | 推文件、抓日志、截图 | Android platform-tools |

## 1. Dungeon Maker 1.11.32

| 项目 | 要求 |
|---|---|
| 游戏 | **Dungeon Maker** 1.11.32（2025-10 版本） |
| 包名 | `com.GameCoaster.DungeonMaker` |
| 引擎 | Unity 2021.3.45f2，IL2CPP，arm64-v8a |
| 购买 | <https://play.google.com/store/apps/details?id=com.GameCoaster.DungeonMaker> |
| 你要提供 | 完整 APK（不要只给 `assets/`） |
| 关键文件 | `assets/bin/Data/data.unity3d`、`lib/arm64-v8a/libil2cpp.so`、`libunity.so`、`libmain.so` |
| 说明 | 需要完整 APK，Unity 2021 会读 APK 中央目录；`assets` 必须 store 方式重打包 |

## 2. Dungeon Squad 1.08.12

| 项目 | 要求 |
|---|---|
| 游戏 | **Dungeon Squad** 1.08.12 |
| 包名 | `com.GameCoaster.DungeonSquad` |
| 引擎 | Unity 2021.3.45f1，IL2CPP，arm64-v8a |
| 购买 | <https://play.google.com/store/apps/details?id=com.GameCoaster.DungeonSquad> |
| 你要提供 | 完整 APK |
| 状态 | 过场后黑屏，尚未完成；发布包只有排错脚本和笔记 |

## 3. Dungeon Village 2

| 版本 | 包名 | 引擎 | 购买 |
|---|---|---|---|
| 1.2.6 EN | `net.kairosoft.android.bouken2` | Unity 2018.4.11f1 | <https://play.google.com/store/apps/details?id=net.kairosoft.android.bouken2> |
| 1.6.0 CN | `net.kairosoft.android.bouken2` | Unity 2022.3.62f2 | 同上（商店当前版本；中文需 1.4.4+） |

你要提供：对应版本的完整 APK。中文版需要自带 CJK 字体的版本；
发布包里的字体替换脚本只处理你自己的副本。

## 4. Game Dev Story

| 版本 | 包名 | 引擎 | 购买 |
|---|---|---|---|
| 2.0.9 CN（雷霆） | `com.leiting.gamedev3` | Unity 2018.4.13f1 | <https://play.google.com/store/apps/details?id=com.leiting.gamedev3> |
| 2.6.9 | `net.kairosoft.android.gamedev3en` | Unity 2022.3.62f2 | <https://play.google.com/store/apps/details?id=net.kairosoft.android.gamedev3en> |
| 2.7.2 | `net.kairosoft.android.gamedev3en` | Unity 2022.3.62f2 | 同上（当前版本） |

## 5. Beastie Bay / 开拓神秘岛

| 版本 | 包名 | 引擎 | 购买 |
|---|---|---|---|
| 2.3.4 EN | `net.kairosoft.android.mujin_en` | Unity 2021.3.11f1 | <https://play.google.com/store/apps/details?id=net.kairosoft.android.mujin_en> |
| 2.3.7 CN | `net.kairosoft.android.mujin_en` | Unity 2022.3.62f2 | 同上 / 日文版 `net.kairosoft.android.mujin_ja` |
| 2.3.7 CN（雷霆） | `net.kairosoft.android.mujin_en` | Unity 2022.3.62f2 | 国内商店的正版中文版 |

## 6. WorldBox 0.51.4

| 项目 | 要求 |
|---|---|
| 游戏 | **WorldBox** 0.51.4，**Mono** 构建（不是 IL2CPP） |
| 包名 | `com.mkarpenko.worldbox` |
| 引擎 | Unity 2022.3.62f3 |
| 购买 | <https://play.google.com/store/apps/details?id=com.mkarpenko.worldbox> · <https://store.steampowered.com/app/1206560/> |
| 你要提供 | 官方 APK（含 `assets/Mono/Managed.zip`、`lib/arm64-v8a/libmonosgen-2.0.so`） |
| 说明 | 需要 `ua_host64`；不要用“内置修改器”版，脚本里的偏移按官方版写 |

## 7. Elona+ 2.335

| 项目 | 要求 |
|---|---|
| 游戏 | **Elona+** 2.335（免费软件，不是开源软件） |
| 获取 | 作者 ano 的发布页 / Elona Wiki：<https://elona.fandom.com/wiki/Elona%2B> · 原版 Elona：<https://ylvania.org/elona_e.html> |
| 你要提供 | 完整的 `elona_plus` 游戏目录（`elona.exe` 对应的 Windows 数据、`graphics/`、`sound/` 等） |
| 说明 | 本仓库只提供 Linux/SDL 启动层与补丁脚本，不含游戏素材 |

## 8. 仙剑奇侠传三（PAL3）

| 项目 | 要求 |
|---|---|
| 游戏 | **仙剑奇侠传三** 正版（Steam / 实体光盘） |
| 购买 | <https://store.steampowered.com/app/1536070/> |
| 你要提供 | 正版游戏的数据文件（`PAL3` 资源目录） |
| 开源重制 | [OpenPAL3](https://github.com/dontpanic92/OpenPAL3)（GPL-3.0） |
| 说明 | `ports/pal3` 里的脚本是 GPL-3.0；需要 Rust + aarch64 交叉工具链自行构建 `yaobow` |

## 9. bit Dungeon II 3.56（仅研究）

| 项目 | 要求 |
|---|---|
| 游戏 | **bit Dungeon II** 3.56 |
| 购买 | <https://store.steampowered.com/app/331440/>（Steam）；Android 版包名 `air.com.kintogames.bitDungeonIII` |
| 说明 | Adobe AIR + 加固 ABC，当前无法移植；发布包只有可行性报告，不含 SWF/APK |

## 校验你拿到的是正版

- 从 Google Play / App Store / Steam / 官方站点直接安装或导出。
- 包名、版本号、签名与官方一致。
- 不要使用带 `mod`、`unlocked`、`menu`、`apkmody`、`pdalife` 等字样的包。
- 如果脚本里的版本号对不上，先改脚本里的 `version_name` / 偏移，不要硬套。
