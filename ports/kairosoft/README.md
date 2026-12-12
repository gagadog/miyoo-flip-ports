# Kairosoft 系列移植源码

包含：

- **Dungeon Village 2**（1.2.6 EN / 1.6.0 CN）
- **Game Dev Story**（2.0.9 CN / 2.6.9 / 2.7.2）
- **Beastie Bay / 开拓神秘岛**（2.3.4 EN / 2.3.7 CN）

完整说明见 [docs/ports/kairosoft.md](../../docs/ports/kairosoft.md)。

## 目录

```text
ports/kairosoft/
├─ dungeon-village-2/
│  ├─ en/          # 1.2.6：App 外壳、启动脚本、退出守护
│  └─ cn/          # 1.6.0：重打包 + 字体补丁
├─ game-dev-story/
│  ├─ 2.0.9-cn/
│  ├─ 2.6.9/
│  └─ 2.7.2/
├─ beastie-bay/
│  ├─ 2.3.4/
│  ├─ 2.3.7-cn/
│  └─ 2.3.7-cn-leiting/
└─ shim/           # libkairo.c + 编译/注入/排错脚本
```

每个版本目录里的 `app/` 是可直接改的启动外壳；`*.py` / `*.sh` 是构建与补丁脚本。
仓库里**没有** `game.apk`、`assets/`、`lib/` 或任何字体文件。

## 自备

| 需要 | 说明 |
|---|---|
| 正版 APK | 版本/包名见 [BYO-FILES.md](../../docs/BYO-FILES.md) |
| `ua_host64` | [portmaster-unity](https://github.com/wild1walker/portmaster-unity) 上游（MIT），构建见 [docs/UA-HOST.md](../../docs/UA-HOST.md) |
| CJK 字体 | **用你有权使用的字体**（推荐 OFL 的 Noto Sans CJK / 思源黑体）；脚本里的 `simhei.ttf` 只是占位名 |
| 图标 | 自己制作 |

## 快速步骤

1. 按版本改 `android_package.json` 的 `version_name` / `target_sdk` / `unity_version`。
2. 用 `repack*.py` 在你的 APK 副本上做 store 重打包。
3. 需要中文的版本，用 `patch_fonts_cn.py` / `edit_font_assets.py` 把 CJK 字体
   写进字体资源（先备份原 APK）。
4. 把 `ua_host64`、`game.apk`、`lib/`、`assets/` 按 `app/` 里的目录结构放好。
5. 复制 `app/App/<Game>` 到 `/mnt/SDCARD/App/<Game>`，`chmod +x launch.sh`。
6. 启动；日志在 `run.log`，退出靠 Start+Select。

## 兼容性备注

- 2022.3 的版本必须保留完整 APK（中央目录），不能只拷 `assets/`。
- 1.2.6 是 2018.4，`android_package.json` 的 `unity_version` 不要写成 2022.3。
- 2.7.2 与 2.6.9 的 bundle 布局不同，脚本不能混用。
- 本仓库**不提供**去广告、内购解锁、付费绕过相关脚本或说明。

## 许可

脚本 MIT；游戏、商标、字体归各自权利人。
