# Dungeon Squad 1.08.12 · 可玩移植

**状态：可玩。** 启动、过场、主界面、战斗都正常；本目录保留启动外壳、
补丁脚本和完整的排错记录。

详细记录见 [docs/ports/dungeon-squad.md](../../docs/ports/dungeon-squad.md)。

## 目录

```text
ports/dungeon-squad/
├─ app/
│  ├─ launch.sh          # 启动 + UA_* 环境 + 强制退出
│  └─ exitwatch.py       # Start+Select → SIGKILL ua_host64
├─ scripts/              # 重打包、catalog、IL2CPP/RVA、GL 跟踪、排错探针
└─ README.md
```

## 自备文件

| 文件 | 说明 |
|---|---|
| `game.apk` | 正版 **Dungeon Squad 1.08.12**（`com.GameCoaster.DungeonSquad`，Unity 2021.3.45f1，IL2CPP，arm64-v8a） |
| `ua_host64` | [portmaster-unity](https://github.com/wild1walker/portmaster-unity)（MIT）的 aarch64 构建，**不在本仓库**；见 [docs/UA-HOST.md](../../docs/UA-HOST.md) |
| 图标 | 自己制作，不要用游戏原图 |

购买：<https://play.google.com/store/apps/details?id=com.GameCoaster.DungeonSquad>

## 组装

```text
App/DungeonSquad/
├─ launch.sh
├─ exitwatch.py
├─ config.json
└─ arm64/
   ├─ ua_host64
   ├─ game.apk
   ├─ android_package.json
   ├─ lib/            # APK 自带：libmain / libunity / libil2cpp / lib_burst_generated
   ├─ assets/         # 只放 aa/ 等小文件；bin/Data 由 APK 提供
   └─ data/ files/ cache/ external/
```

`android_package.json` 关键字段：

```json
{
  "package": "com.GameCoaster.DungeonSquad",
  "apk": "game.apk",
  "version_name": "1.08.12",
  "target_sdk": 33,
  "source": "apk",
  "unity_version": "2021.3.45f1"
}
```

- APK 必须按 **store** 方式重打包，保留完整中央目录。
- `scripts/` 里的 catalog 补丁把 Addressables 路径改成普通 `file://`，
  否则贴图全空。
- 用 `UA_ASPECT=16:9` 渲染 640×360 再放大，避免 4:3 裁切。

## 操作

| 键 | 功能 |
|---|---|
| 左摇杆 | 触摸光标 |
| A / X | 点击 / 确认 |
| B / Menu | Android 返回 |
| Start+Select | 强制退出（0.7 秒） |

## 排错记录

早期版本曾在过场后黑屏。问题已解决；`scripts/patch_rt*.py`、
`patch_keep*.py`、`patch_fb*.py` 和 GL trace 脚本保留下来，方便换版本时复查。

## 许可

脚本 MIT；游戏与商标归 GameCoaster。仓库不含游戏文件。
