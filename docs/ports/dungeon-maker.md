# Dungeon Maker 1.11.32 → Miyoo Flip 移植记录

- 日期：2026-12-09
- 目标机：Miyoo Flip，RK3566 aarch64，2 GB RAM，640×480，原厂系统
- 状态：**可玩**（标题、存档读取、地图/战斗界面、声音、Start+Select 强退）
- 分发包：`dist/DungeonMaker-1.11.32-Miyoo-Flip.zip`（262 MB）

## 1. 游戏 / APK

| 项 | 值 |
|---|---|
| 游戏 | Dungeon Maker 1.11.32（Google Play 最新版，2025-10） |
| 包名 | `com.GameCoaster.DungeonMaker` |
| 引擎 | Unity **2021.3.45f2**，真 IL2CPP，仅 arm64-v8a |
| 关键库 | `libil2cpp.so` 32.8 MB、`libunity.so` 18.4 MB、`libmain.so` |
| 数据 | `assets/bin/Data/data.unity3d` 172 MB + `Managed/Metadata/global-metadata.dat` 7.5 MB |
| 附加 | PairIP license provider、Play Billing、GPGS、Firebase（宿主不执行 Java 侧，全部跳过） |

APK 里还有 `libAPKVISION.so` / `libpairipcore.so` / `libstub.so`（mod / 完整性校验），
移植时**不放入 `lib/`**，Unity 也不会加载它们。

## 2. 路线

沿用 dv2-port 的 `ua_host64`（`dv2-port/shim/ua_host_sdk`，2.39 MB，支持真 IL2CPP、
SDL/KMSDRM、指针映射、`UA_ROTATE` 等）。游戏是 16:9 横屏，无需旋转。

```
App/DungeonMaker/
  config.json  icon.png  cover.png  launch.sh  exitwatch.py  instructions.txt
  arm64/
    ua_host64                # dv2-port/shim/ua_host_sdk
    game.apk                 # 全部 assets 以 store 方式重打包（Unity 的 ApkAddCentralDirectory 要求）
    android_package.json     # source=apk, unity_version=2021.3.45f2
    lib/                     # libmain/libunity/libil2cpp（APK 原有，不含 mod 库）
    assets/                  # 只保留 aa/Addressables + streaming 小文件；bin/Data 由 APK 提供
    data/ files/ cache/ external/
```

关键点：

1. **必须有 `game.apk`**。Unity 2021 用 `ApkAddCentralDirectory` 从 APK 读 `bin/Data`；
   只有解包的 `assets/` 时启动会报 “Not enough storage space to install required resources.”。
   assets 必须 **store**，deflate 的条目读不了。
2. **`assets/bin` 可以删**（本地/设备上已验证）。`assets/aa` 和根目录的小文件保留即可，
   省 176 MB。
3. `android_package.json` 用 `source: apk`，让宿主采用真实的 versionName / targetSdk。
4. Google Play Games 登录和 IAP 在宿主上抛 `NullReferenceException`，游戏自己 catch，
   继续离线运行；云存档不可用。

## 3. 输入

```
UA_POINTER=touch
UA_POINTER_MOVE=lstick
UA_POINTER_SPEED=2          # 960 px/s
UA_POINTER_BUTTONS="a:left"
UA_KEYMAP="b:back,guide:back"
```

- 左摇杆移动光标，A 点击（触摸事件）。
- B / Menu = Android Back。
- 游戏本身也吃手柄按键（标题菜单按 A 能确认）。
- Start+Select 强退由 `exitwatch.py` 直接读 `/dev/input/event5`，700 ms 长按后
  `SIGKILL ua_host64`；启动后 1.5 s 内忽略幽灵按键。

## 4. 实测

- `[display] fullscreen 640x480, 60 Hz ... Mali-G52 GLES 3.2`
- `ApplicationInfo com.GameCoaster.DungeonMaker version 1.11.32`
- 标题 / 存档继续 / 地图 / 战斗布阵均正常，60 fps（加载时 20-30 fps）
- RSS 约 730–900 MB，2 GB 机器可用
- ALSA PCM `state: RUNNING`，声音正常
- 存档在 `arm64/data`，已验证“继续”能读到上次进度

## 5. 已知问题

- **16:9 → 4:3 横向裁切**：640×480 下左右各裁掉约 12%。
  左侧“投降”、右侧部分图标会被切到；核心操作不受影响。
  尝试过 `UA_RENDER_SIZE`，宿主会保持面板 4:3，不能做上下黑边；SDL 路径下
  `UA_ASPECT` 也不生效，所以暂未修。
- GPGS / IAP 报错（已 catch），无云存档、无内购界面。
- 首次加载 15–30 s。

## 6. 复现

```bash
# 1. 解包 + 检查
unzip DungeonMaker-v1.11.32.apk -d work/apk_raw

# 2. 生成 store 版 APK
python3 scripts/repack_store.py apk/DungeonMaker-v1.11.32.apk \
        build/app/App/DungeonMaker/arm64/game.apk

# 3. 组 App 树
bash scripts/build_layout.sh
bash scripts/make_assets.sh        # 图标 + 删除 assets/bin

# 4. 打包
python3 scripts/build_zip.py
```

设备调试：`/tmp/cmd_to_run.sh` + kill MainUI；截图用 `<root>/shot.req` → `shot-N.ppm`。
输入测试脚本：`scripts/uinput_pad.py`（/dev/uinput 虚拟 Xbox 手柄）。
