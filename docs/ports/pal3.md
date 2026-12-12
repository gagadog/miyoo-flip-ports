# 仙剑奇侠传三 · OpenPAL3 my355 移植

[OpenPAL3](https://github.com/dontpanic92/OpenPAL3) 是仙剑奇侠传三的开源重制
（Rust + wgpu），本目录是把它交叉编译到 **Miyoo Flip（RK3566 / aarch64 / Mali-G52）**
的构建与启动脚本。

> 本目录的脚本衍生自 OpenPAL3，按 **GPL-3.0** 发布，见
> [`LICENSE-GPL-3.0.txt`](LICENSE-GPL-3.0.txt)。
> **不包含** 仙剑三的游戏数据、模型、贴图、音乐或编译好的 `yaobow` 二进制。
> 你需要自己拥有正版《仙剑奇侠传三》。

## 目录

```text
ports/pal3/my355/
├─ env-cross.sh            # 交叉编译环境（Buildroot aarch64）
├─ build-yaobow.sh         # cargo build -p yaobow --features my355
├─ build-ffmpeg7.sh        # 交叉编译 FFmpeg 7
├─ build-libffi.sh         # libffi
├─ build-bringup.sh        # 最小 bring-up 程序
├─ package.sh              # strip + 收集 NEEDED
├─ run-*.sh / check-*.sh   # 设备上跑 / 查库
├─ gen_pal3_glyphs.py      # 生成中文字形表
├─ gen_gb2312_ranges.py
├─ app/                    # App 启动外壳（launch.sh / yaobow.toml / config）
└─ bringup/                # 最小 Rust 窗口程序
```

## 构建

前置：

- Rust（`rustup target add aarch64-unknown-linux-gnu`）
- Miyoo Flip SDK（Buildroot 2022.11.3，gcc 11.3）
- 上游 OpenPAL3 源码（把本目录放回 `openpal3/port/my355`）

```sh
# 1. 准备环境（在 WSL / Linux 里）
source port/my355/env-cross.sh

# 2. 依赖
bash port/my355/build-libffi.sh
bash port/my355/build-ffmpeg7.sh

# 3. 主程序
bash port/my355/build-yaobow.sh

# 4. 打包（strip、检查 NEEDED）
bash port/my355/package.sh
```

`build-yaobow.sh` 使用 `--no-default-features --features my355`，避免拉入
桌面端的 Wayland/X11 依赖，只保留 KMSDRM/GLES 路径。

## 设备布局

```text
/mnt/SDCARD/App/PAL3/
├─ bin/yaobow
├─ lib/                 # 你自己构建的依赖（SDL2、FFmpeg 等）
├─ yaobow.toml
├─ home/
├─ save/
└─ launch.sh
```

`launch.sh` 的几个关键点：

```sh
export YAOBOW_CONFIG="$APP/yaobow.toml"
export SDL_VIDEODRIVER=kmsdrm
export SDL_AUDIODRIVER=alsa
export PAL3_MINIMAL_UI_FONT=1
export PAL3_FONT_SCALE=0.95
export YAOBOW_PAL3_COMBAT_TRIAL=1   # 打开剧情战斗
```

- 原厂系统由 `runmiyoo.sh` 负责退出/回到 MainUI，**不要在 launch.sh 里
  kill/start MainUI**，会和 supervisor 打架。
- 字体用游戏自带的宋体（`SimSun`），只在运行时读取，不随仓库分发。
- Mali-G52 的纹理上限按 4096×8192 控制字形图集。

## 状态

- **可玩**（持续完善）：640×480 / KMSDRM 下能进游戏、跑剧情、开菜单。
- 已处理：中文字形、商店/道具交互、宝箱/机关到达判定、对话按键释放。
- 已打开 `YAOBOW_PAL3_COMBAT_TRIAL=1` 试验剧情战斗。
- 性能与长时间稳定性还在调；部分场景可能掉帧。
- 发布包只含脚本，**不含** `yaobow` 二进制和游戏数据。

## 许可

- 本目录脚本：**GPL-3.0**（OpenPAL3 衍生）。
- OpenPAL3 上游：GPL-3.0。
- 《仙剑奇侠传三》游戏数据与商标：软星科技 / 大宇资讯，保留所有权利。
