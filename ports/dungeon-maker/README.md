# Dungeon Maker 1.11.32 · Miyoo Flip 移植源码

**状态：可玩。** 完整版说明见 [docs/ports/dungeon-maker.md](../../docs/ports/dungeon-maker.md)。

## 本目录有什么

```text
ports/dungeon-maker/
├─ app/
│  ├─ launch.sh          # 启动 + CPU 解锁 + 显示/音频交接 + 强退守护
│  ├─ exitwatch.py       # Start+Select → SIGKILL ua_host64
│  ├─ config.json        # 原厂 App 列表元数据
│  └─ instructions.txt   # 操作说明
└─ scripts/
   ├─ repack_store.py    # 把 APK 按 store 方式重打包
   ├─ make_assets.sh     # 只保留 assets/aa 等小文件
   ├─ build_layout.sh    # 生成 App/DungeonMaker 目录树
   ├─ build_zip.py       # 打设备安装 zip
   ├─ uinput_pad.py      # 虚拟手柄调试
   └─ inspect_*.sh       # APK / host / 输入探查
```

## 自备文件

| 文件 | 说明 |
|---|---|
| `game.apk` | 你购买的正版 **Dungeon Maker 1.11.32**（`com.GameCoaster.DungeonMaker`，Unity 2021.3.45f2，arm64-v8a） |
| `ua_host64` | [portmaster-unity](https://github.com/wild1walker/portmaster-unity)（MIT）的 Unity Android host，**不在本仓库**；构建见 [docs/UA-HOST.md](../../docs/UA-HOST.md) |
| 图标 | 自己制作，不要用游戏原图 |

## 组装

```sh
# 1. 解包/重打包（在你自己的 APK 副本上）
python3 scripts/repack_store.py game.apk game-store.apk

# 2. 生成设备树
bash scripts/build_layout.sh

# 3. 放入
#    App/DungeonMaker/arm64/ua_host64
#    App/DungeonMaker/arm64/game.apk
#    App/DungeonMaker/arm64/android_package.json
#    App/DungeonMaker/arm64/lib/   ← APK 里的 libmain/libunity/libil2cpp
#    App/DungeonMaker/arm64/assets/aa/...
```

`android_package.json` 必须是：

```json
{
  "package": "com.GameCoaster.DungeonMaker",
  "apk": "game.apk",
  "version_name": "1.11.32",
  "target_sdk": 33,
  "source": "apk",
  "unity_version": "2021.3.45f2"
}
```

## 操作

| 键 | 功能 |
|---|---|
| 左摇杆 | 移动触摸光标 |
| A | 点击 / 确认 |
| B / Menu | Android Back |
| Start+Select | 强退（0.7 秒） |

## 已知问题

- 游戏原生 16:9，640×480 下上下会裁掉约 12%；菜单和部分文字偏小。
- `UA_RENDER_SIZE` / `UA_ASPECT` 在 SDL 路径下效果有限。
- GPGS / IAP 初始化会抛 `NullReferenceException`，游戏自己 catch；无云存档。
- 内存占用约 730–900 MB，2 GB 机器够用但别开太多后台。

## 许可

脚本 MIT；游戏与商标归 GameCoaster。仓库不含游戏文件。
