# 仙剑奇侠传三 · OpenPAL3 my355 移植源码

**GPL-3.0**（衍生自 [OpenPAL3](https://github.com/dontpanic92/OpenPAL3)）。

完整说明见 [docs/ports/pal3.md](../../docs/ports/pal3.md)。

## 内容

```text
ports/pal3/
├─ LICENSE-GPL-3.0.txt
├─ README.md
└─ my355/
   ├─ env-cross.sh
   ├─ build-yaobow.sh
   ├─ build-ffmpeg7.sh / build-libffi.sh
   ├─ build-bringup.sh
   ├─ package.sh
   ├─ check-*.sh / run-*.sh
   ├─ gen_pal3_glyphs.py / gen_gb2312_ranges.py
   ├─ app/            # launch.sh / yaobow.toml / config.json
   └─ bringup/        # 最小 Rust 窗口程序
```

## 自备

| 需要 | 说明 |
|---|---|
| 《仙剑奇侠传三》正版数据 | Steam <https://store.steampowered.com/app/1536070/> 或实体光盘 |
| OpenPAL3 源码 | <https://github.com/dontpanic92/OpenPAL3>（GPL-3.0） |
| Rust + aarch64 target | `rustup target add aarch64-unknown-linux-gnu` |
| Miyoo Flip SDK | Buildroot 2022.11.3 / gcc 11.3 |
| FFmpeg 7 / libffi | 用 `build-ffmpeg7.sh` / `build-libffi.sh` 交叉编译 |

## 构建

把 `my355/` 放回 `openpal3/port/my355`，然后：

```sh
source port/my355/env-cross.sh
bash port/my355/build-libffi.sh
bash port/my355/build-ffmpeg7.sh
bash port/my355/build-yaobow.sh
bash port/my355/package.sh
```

## 注意

- 本目录**不含** `yaobow` 编译产物，也不含游戏数据。
- 原厂系统由 `runmiyoo.sh` 管理 MainUI，`launch.sh` 里不要 kill/start MainUI。
- 字体用游戏自带宋体，运行时读取，不随仓库分发。

## 许可

本目录脚本：GPL-3.0，见 [`LICENSE-GPL-3.0.txt`](LICENSE-GPL-3.0.txt)。
《仙剑奇侠传三》数据与商标：软星科技 / 大宇资讯。
