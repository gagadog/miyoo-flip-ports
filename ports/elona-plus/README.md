# Elona+ 2.335 · 移植源码

完整说明见 [docs/ports/elona-plus.md](../../docs/ports/elona-plus.md)。

## 目录

```text
ports/elona-plus/
├─ src/
│  ├─ launch.sh                 # Wayland / KMSDRM 自适应
│  ├─ Elona Plus 2.335.sh       # Ports 入口
│  ├─ Elona Settings.sh         # 设置界面
│  ├─ patch_launcher.py
│  ├─ patch_launcher_auto.py    # 自动分辨率
│  ├─ patch_libmain.py
│  ├─ compat/game_hooks.c       # LD_PRELOAD 兼容层
│  ├─ mods/radial/src/radial.c  # 环形菜单
│  ├─ build_radial.sh
│  └─ gen_radial_labels.py
├─ patch-r5/ apply.sh + PATCH.txt
├─ patch-r6/ apply.sh + PATCH.txt
├─ hotkey/ elona_hotkey.c + build_hotkey.sh
├─ BUILD.md
└─ PLAN.md
```

## 自备

- **Elona+ 2.335** 完整游戏目录（免费软件，从作者发布页/ Elona Wiki 下载）。
  游戏数据、图像、音乐受版权保护，**不在本仓库**。
- 设备端 PortMaster（可选，用于手柄映射/gptokeyb）。
- 交叉编译用 Miyoo Flip SDK（见 [TOOLCHAIN.md](../../docs/TOOLCHAIN.md)）。

## 安装

```text
/storage/roms/ports/Elona Plus.sh
/storage/roms/ports/Elona Settings.sh
/storage/roms/ports/elona_plus/      ← 你自己的游戏目录
```

```sh
chmod +x "Elona Plus.sh" "Elona Settings.sh" elona_plus/launch.sh
```

首次启动选分辨率/语言/按键；存档在 `elona_plus/assets/save/`。

## 构建

```sh
source ../../miyoo-sdk/env.sh          # 或你的 Buildroot 环境
bash src/build_radial.sh
bash hotkey/build_hotkey.sh
```

SDL3 需要 `wayland + kmsdrm + offscreen + dummy` 视频后端，
`alsa + disk + dummy` 音频后端；`libwayland` / `libxkbcommon` 运行时 dlopen。

## 状态

- 设备上验证过启动、输入、音频、ELF 重定位。
- ROCKNIX / ArkOS 的实机覆盖仍在补。
- 发布包不含 239 MB 的游戏数据；只含脚本和构建说明。

## 许可

脚本 MIT；Elona / Elona+ 归作者 ano / Noa，保留所有权利。
