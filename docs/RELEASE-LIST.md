# 发布清单 · 每个移植对应的源码与下载

仓库：<https://github.com/gagadog/miyoo-flip-ports>

> English overview: [README.en.md](../README.en.md)

所有发布包都**不含游戏**。每个包里的 `README-必读.txt` 都写了该游戏需要自备的文件。
自备清单总表见 [BYO-FILES.md](BYO-FILES.md)。

**状态：除 bit Dungeon II（仅研究）外均可玩；Game Dev Story 部分 UI/文字仍有问题。**

| 游戏 | 版本 | 源码目录 | 发布页 | 直接下载 | 自备 |
|---|---|---|---|---|---|
| Dungeon Maker | 1.11.32 | [`ports/dungeon-maker`](../ports/dungeon-maker) | [dungeon-maker-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/dungeon-maker-v0.1.0) | [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/dungeon-maker-v0.1.0/dungeon-maker-skeleton-v0.1.0.zip) | 正版 APK + `ua_host64` |
| Dungeon Squad | 1.08.12 | [`ports/dungeon-squad`](../ports/dungeon-squad) | [dungeon-squad-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/dungeon-squad-v0.1.0) | [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/dungeon-squad-v0.1.0/dungeon-squad-skeleton-v0.1.0.zip) | 正版 APK + `ua_host64` |
| Dungeon Village 2 | 1.2.6 / 1.6.0 | [`ports/kairosoft/dungeon-village-2`](../ports/kairosoft/dungeon-village-2) | [dungeon-village-2-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/dungeon-village-2-v0.1.0) | [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/dungeon-village-2-v0.1.0/dungeon-village-2-skeleton-v0.1.0.zip) | 正版 APK + `ua_host64` + CJK 字体 |
| Game Dev Story | 2.0.9 / 2.6.9 / 2.7.2 | [`ports/kairosoft/game-dev-story`](../ports/kairosoft/game-dev-story) | [game-dev-story-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/game-dev-story-v0.1.0) | [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/game-dev-story-v0.1.0/game-dev-story-skeleton-v0.1.0.zip) | 正版 APK + `ua_host64` + CJK 字体（部分 UI/文字有问题） |
| Beastie Bay / 开拓神秘岛 | 2.3.4 / 2.3.7 | [`ports/kairosoft/beastie-bay`](../ports/kairosoft/beastie-bay) | [beastie-bay-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/beastie-bay-v0.1.0) | [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/beastie-bay-v0.1.0/beastie-bay-skeleton-v0.1.0.zip) | 正版 APK + `ua_host64` + CJK 字体 |
| WorldBox | 0.51.4 | [`ports/worldbox`](../ports/worldbox) | [worldbox-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/worldbox-v0.1.0) | [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/worldbox-v0.1.0/worldbox-skeleton-v0.1.0.zip) | 正版 Mono APK + `ua_host64` |
| Elona+ | 2.335 | [`ports/elona-plus`](../ports/elona-plus) | [elona-plus-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/elona-plus-v0.1.0) | [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/elona-plus-v0.1.0/elona-plus-skeleton-v0.1.0.zip) | Elona+ 2.335 游戏目录（免费软件） |
| 仙剑奇侠传三 | OpenPAL3 my355 | [`ports/pal3`](../ports/pal3) | [pal3-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/pal3-v0.1.0) | [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/pal3-v0.1.0/pal3-skeleton-v0.1.0.zip) | 正版 PAL3 数据 + Rust 工具链（GPL-3.0） |
| bit Dungeon II | 3.56 | [`ports/bit-dungeon-2`](../ports/bit-dungeon-2) | [bit-dungeon-2-v0.1.0-notes](https://github.com/gagadog/miyoo-flip-ports/releases/tag/bit-dungeon-2-v0.1.0-notes) | [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/bit-dungeon-2-v0.1.0-notes/bit-dungeon-2-notes-v0.1.0.zip) | 仅可行性研究，无移植 |

## 通用 Ports 模板（另一个仓库）

| 项目 | 源码 | 发布 |
|---|---|---|
| Miyoo / 通用 Ports 启动模板 | <https://github.com/gagadog/miyoo-ports-template> | [v1.0.0](https://github.com/gagadog/miyoo-ports-template/releases/tag/v1.0.0) · [zip](https://github.com/gagadog/miyoo-ports-template/releases/download/v1.0.0/miyoo-ports-template-v1.0.0.zip) |

包含 `launch.sh`、`hotkey`（源码 + aarch64 静态二进制）、`exitwatch.py`、
`config.sample.json`、`port.sample.json`、设备路径/环境变量文档。
**不含游戏。**

## 校验

每个 Release 都附带 `SHA256SUMS.txt`。下载后：

```sh
sha256sum -c SHA256SUMS.txt
```
