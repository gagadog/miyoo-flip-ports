# bit Dungeon II 3.56 · 可行性研究

**结论：在 Miyoo Flip 上不可移植（至少不值得）。**
完整报告见 [FEASIBILITY.md](FEASIBILITY.md)。

## 为什么

- 它不是 Unity，也不是原生 C/C++，而是 **Adobe AIR / Flash AS3** 应用。
- `assets/bitDungeonII.swf` 17 MB，里面只有一个 `DoABC` 标签，ABC 头被
  **加密/混淆**（`01 00 00 00 "merged" ...`），Ruffle/AwayFL 反编译得到的是假数据。
- Android 的 `libCore.so` 是 **bionic + JNI + Android Framework** 目标，
  需要 `libandroid.so`、`Activity`、`GLSurface`、`AssetManager`，
  不是 Elona 那种 `bionic→glibc` shim 能解决的。
- Linux 没有 arm64 的 AIR 运行时；Adobe/HARMAN AIR 只支持
  Windows / macOS / Android / iOS。

## 目录

```text
ports/bit-dungeon-2/
└─ FEASIBILITY.md     # 版本、APK 结构、Ruffle 测试、替代方案
```

仓库**不包含** `bitDungeonII.swf`、APK、`libCore.so` 或任何解包资源。

## 替代方案

如果目标是“在 Flip 上玩地牢类”，建议：

1. **Shattered Pixel Dungeon**（Java/libGDX，开源，有 ARM Linux 路径）
2. **CDDA / Dungeon Crawl Stone Soup**（原生 Linux ARM）
3. 如果一定要 bit Dungeon II：先找到**未加密的旧版 SWF**，再试 Ruffle；
   目前没有验证过。

## 自备

Steam 正版 <https://store.steampowered.com/app/331440/> 或 Android 正版
（`air.com.kintogames.bitDungeonIII`），仅用于自己的格式分析。

## 许可

文档 CC BY-NC 4.0；游戏与商标归 Kinto Games。
