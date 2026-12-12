# Kairosoft 系列：Dungeon Village 2 / Game Dev Story / Beastie Bay

三个游戏共用一套 Unity IL2CPP → `ua_host64` 的移植方法，只是版本、包名、
资源布局不同。

## 版本与包名

| 游戏 | 版本 | 包名 | Unity | 源码目录 |
|---|---|---|---|---|
| Dungeon Village 2 EN | 1.2.6 | `net.kairosoft.android.bouken2` | 2018.4.11f1 | `ports/kairosoft/dungeon-village-2/en` |
| Dungeon Village 2 CN | 1.6.0 | `net.kairosoft.android.bouken2` | 2022.3.62f2 | `ports/kairosoft/dungeon-village-2/cn` |
| Game Dev Story CN | 2.0.9 | `com.leiting.gamedev3` | 2018.4.13f1 | `ports/kairosoft/game-dev-story/2.0.9-cn` |
| Game Dev Story | 2.6.9 | `net.kairosoft.android.gamedev3en` | 2022.3.62f2 | `ports/kairosoft/game-dev-story/2.6.9` |
| Game Dev Story | 2.7.2 | `net.kairosoft.android.gamedev3en` | 2022.3.62f2 | `ports/kairosoft/game-dev-story/2.7.2` |
| Beastie Bay EN | 2.3.4 | `net.kairosoft.android.mujin_en` | 2021.3.11f1 | `ports/kairosoft/beastie-bay/2.3.4` |
| Beastie Bay CN | 2.3.7 | `net.kairosoft.android.mujin_en` | 2022.3.62f2 | `ports/kairosoft/beastie-bay/2.3.7-cn` |

## 共同点

- 全部是 **Unity IL2CPP + arm64-v8a**，没有 32 位库。
- 全部通过 `ua_host64` 加载 APK 自带的 `libmain/libunity/libil2cpp`。
- 原生 16:9，640×480 下全屏拉伸；菜单文字偏小但可读。
- 触摸优先：左摇杆移光标，X 在光标处点击，A = Enter，B/Menu = Back。
- 存档在 `/mnt/sdcard/Android/data/<package>/files*/`。
- `Start+Select` 由 `exitwatch.py` 直接读 evdev 强杀。

## 目录结构

```text
ports/kairosoft/
├─ dungeon-village-2/
│  ├─ en/                  # 1.2.6：脚本 + App 启动外壳
│  └─ cn/                  # 1.6.0：字体/资源补丁脚本
├─ game-dev-story/
│  ├─ 2.0.9-cn/
│  ├─ 2.6.9/
│  └─ 2.7.2/
├─ beastie-bay/
│  ├─ 2.3.4/
│  ├─ 2.3.7-cn/
│  └─ 2.3.7-cn-leiting/
└─ shim/                   # libkairo.so：IL2CPP → ua_host 的胶水层
```

## 关键步骤

1. **APK 必须完整保留**
   Unity 2022.3 会按中央目录读 `assets/bin/Data`。只解出 `assets/` 再跑会报
   `Not enough storage space to install required resources`。用 `repack.py`
   按 **store** 方式重打包。

2. **`android_package.json` 填真实版本**

   ```json
   {
     "package": "net.kairosoft.android.bouken2",
     "apk": "game.apk",
     "version_name": "1.6.0",
     "target_sdk": 33,
     "source": "apk",
     "unity_version": "2022.3.62f2"
   }
   ```

   版本写错会让 Unity 去找不存在的资源目录，卡在 LOADING。

3. **`libkairo.so` 胶水层**
   `shim/libkairo.c` 提供 Kairosoft 特有的符号（字体、保存路径、JNI 辅助），
   由 `build_tramp*.sh` / `build_fix.sh` 编进 APK 的加载链。它不修改游戏逻辑，
   只补平台差异。

4. **中文字体**
   2018.4 的英文版没有 CJK 字形，需要往字体资源里塞一个 CJK TTF。
   **仓库不附带字体。** 请使用你有权使用的字体，推荐 OFL 授权的
   **Noto Sans CJK / 思源黑体**；脚本里的 `simhei.ttf` 只是作者当时的占位名，
   把 `CJK_TTF` / `ttf` 路径换成你的字体即可。不要分发 Windows 自带字体。

5. **输入**
   ```sh
   UA_POINTER=touch
   UA_POINTER_MOVE=lstick
   UA_POINTER_SPEED=2
   UA_POINTER_BUTTONS="a:left"
   UA_KEYMAP="b:back,guide:back"
   ```
   Game Dev Story / Beastie Bay 也可以纯按键：A 确定、B 返回、方向键导航。

6. **强退**
   `exitwatch.py` 默认杀 `ua_host*`；Kairosoft 的进程名也是 `ua_host64`。

## 已知问题

- **Dungeon Village 2 1.2.6**：New Game 画面最后一行（Adventurer Name 下方）
  是开始按钮，文字可能不显示，点那一行空白处即可。
- **文字输入**：没有输入法。游戏会保留默认名字并立即关闭输入框，不会卡死。
- **1.6.0 CN / 2.3.7 CN**：字体补丁后按钮/菜单正常，但极少数动态文本仍可能
  缺字；换更完整的 CJK 字体会更好。
- **广告/内购**：本仓库不提供任何去广告、内购绕过或付费解锁补丁。
  离线运行时游戏自带的 SDK 可能报错，属于预期。
- **2.7.2 的 bundle 布局和 2.6.9 不同**，脚本不能混用。
- **Game Dev Story 部分 UI/文字有问题**：可玩，但某些按钮/文本可能缺失或
  排版异常（2.0.9 CN / 2.6.9 / 2.7.2 表现不同）。换字体、换版本或用
  对应版本的脚本能改善；不保证完全一致。

## 发布包

`dungeon-village-2-skeleton-v0.1.0.zip`、`game-dev-story-skeleton-v0.1.0.zip`、
`beastie-bay-skeleton-v0.1.0.zip` 只含脚本、启动外壳和说明。
游戏 APK 请按 [BYO-FILES.md](../BYO-FILES.md) 自备。
