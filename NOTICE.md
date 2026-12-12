# 第三方组件与商标声明

本仓库**不包含**下列第三方内容，仅在文档/脚本中引用其名称或接口。

## 运行时与工具

| 名称 | 用途 | 许可 / 来源 | 是否随仓库分发 |
|---|---|---|---|
| `ua_host64`（portmaster-unity） | Unity Android 游戏在 ARM64 Linux 上运行 | **MIT**，Copyright (c) 2026 wild1walker，<https://github.com/wild1walker/portmaster-unity> | **否**，需自行构建/获取 |
| SDL2 / SDL3 | 显示、输入、音频 | zlib license，<https://www.libsdl.org/> | **否**（源码中只有调用） |
| Il2CppDumper | 分析 IL2CPP 符号（仅开发时） | 上游项目许可 | **否** |
| UnityPy | 检查/修改 Unity 资源（仅开发时） | MIT，上游项目 | **否** |
| stb_image_write / stb_truetype | 截图/字体实验头文件 | public domain / MIT | **是**，仅 `ports/kairosoft/shim/` |
| OpenPAL3 | 仙剑三开源重制 | GPL-3.0，<https://github.com/dontpanic92/OpenPAL3> | 仅 `ports/pal3` 下的移植脚本，GPL-3.0 |

## 游戏与商标

以下名称仅用于说明兼容性，商标与游戏内容归各自权利人：

- **Dungeon Maker / Dungeon Squad** — GameCoaster
- **Dungeon Village 2 / Game Dev Story / Beastie Bay** — Kairosoft
- **WorldBox** — Maxim Karpenko
- **Elona / Elona+** — Noa / ano（免费软件，素材仍受版权保护）
- **仙剑奇侠传三** — 软星科技 / 大宇资讯（Softstar）
- **bit Dungeon II** — Kinto Games
- **Miyoo Flip** — Miyoo

## 游戏数据

所有游戏 APK、资源包、原生库、反编译代码、字体、图标、截图均**不在**本仓库，
也不在任何 Release 中。使用者必须自行合法取得游戏。

如果你是本仓库中某个脚本/片段的原作者并希望更正署名，请开 issue。
