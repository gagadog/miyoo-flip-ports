# 像素地下城2（bit Dungeon II）→ Miyoo Flip 可行性结论

日期：2026-12-11
样机：Miyoo Flip / RK3566 / aarch64 / 640x480 / KMSDRM

## 1. 确认是哪一款

“像素地下城2”是 **bit Dungeon II**（Kinto Games，Steam app 331440 的中文名）。
安卓包名：`air.com.kintogames.bitDungeonIII`
测试样本：网上流传的 v3.56 备份包（仅用于格式分析，仓库不提供），58 MB，仅 `arm64-v8a`。

> 注：另有一个 `com.seklum.pixeldungeon2`（英文 Pixel Dungeon 2），和这个不是同一款。

## 2. 技术构成（拆包结果）

```
apk/
  assets/bitDungeonII.swf        17 MB   ← 游戏本体（AS3 字节码 + 美术/关卡）
  assets/META-INF/AIR/application.xml   ← AIR 32.0 描述文件
  lib/arm64-v8a/libCore.so       21 MB   ← Adobe AIR 运行时（Android 版）
  lib/arm64-v8a/libysshared.so   334 KB
  classes.dex                    548 KB  ← AIR 的 Android 启动壳
```

`libCore.so` 的依赖包含 `libandroid.so / liblog.so / libEGL.so / libGLESv2.so /
libOpenSLES.so / libjnigraphics.so`，并有 135 个 `Java_*` JNI 导出——
也就是说它跑起来需要 **Android 的 Java 框架（Activity / GLSurface / AssetManager）**。

结论：**不是 Unity，也不是原生 C/C++ 游戏，而是 Adobe AIR（Flash AS3）应用。**

## 3. 为什么常规移植路线走不通

1. **没有 ARM64 Linux 版 AIR 运行时**
   - Adobe/HARMAN AIR 只支持 Windows / macOS / Android / iOS；
   - Linux 桌面版停在 AIR 2.6（x86 32 位），没有 ARM 版；
   - 安卓的 `libCore.so` 是 bionic + JNI + Android Framework 目标，
     和 Elona 那种「bionic→glibc shim 拉 .so」不是一回事：
     shim 只能补 libc/libm，补不了 `libandroid.so` 背后的 Java 世界。

2. **Ruffle（唯一现实的 Flash 替代运行时）实测跑不起来**
   - 用 Ruffle 0.8.0 Desktop 直接加载 `bitDungeonII.swf`：
     ```
     ERROR ruffle_core::avm2: Error loading AVM2 ABC:
       VerifyError: Error #1107: The ABC data is corrupt
     ...
     ReferenceError: Error #1065: Variable Main is not defined.
     ```
   - 解析 SWF 标签后确认：文件里只有一个 `DoABC` 标签（955 KB），
     但数据开头是 `01 00 00 00 "merged" ...`，
     不是标准 ABC 头（正常应为 minor/major 版本号）。
   - 即游戏字节码被**加壳/混淆**，由 AIR 运行时在内存里解密后再执行；
     静态工具（Ruffle/AwayFL/反编译）拿到的都是坏数据。
     所以不是“Ruffle 兼容性差一点”，而是**字节码本身不可读**。

3. **重写不现实**
   17 MB 美术/关卡 + 完整 ARPG 逻辑；即使能导出资源，
   等于重做一个游戏，不属于“移植”。

## 4. 目前能想到的替代方案

| 方案 | 可行性 | 说明 |
|---|---|---|
| 原生跑 AIR APK | ✗ | 需要 Android 运行时（Waydroid 类方案），Flip 上无 |
| Ruffle 原生/WASM | ✗（此 SWF） | ABC 加壳，加载即失败 |
| 找未加壳的旧版/汉化 SWF 再试 Ruffle | ? | 汉化版 v3.3（41 MB）未验证；若字节码可读，才可能走「浏览器 + Ruffle WASM」路线，仍需设备上测 WebGL/手柄 |
| 换同类开源游戏移植 | 可行但工作量大 | 如 Shattered Pixel Dungeon（Java/libGDX，需 JRE+GLES 后端）；CDDA 已有 Linux ARM 构建 |

## 5. 建议

- 不要把时间花在「直接移植 bit Dungeon II」上，硬阻塞点（AIR + 加壳）无法绕过。
- 如果目标是“在 Flip 上玩到像素地牢类”，优先评估：
  1) CDDA / Dungeon Crawl Stone Soup 等已有 ARM Linux 原生版的游戏；
  2) Shattered Pixel Dungeon 的桌面版移植（技术栈重，但开源、非加壳）。
- 如果一定要这一款：唯一悬念是**未加壳的汉化版 SWF** 能否被 Ruffle 读取；
  验证成本低（PC 上跑一次 Ruffle 即可），可以再试。

## 6. 已留档

- `apk/bitDungeonII-v3.56-arm64.apk`（原包）
- `notes/bitDungeonII.swf`（从 APK 提取的游戏本体，供后续 Ruffle 试验）
