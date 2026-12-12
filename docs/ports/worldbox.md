# WorldBox 0.51.4 → Miyoo Flip (RK3566 / Knulli) 移植可行性报告

- 日期：2026-12-07
- 状态：**可玩**（部分 UI / 长时稳定性仍在观察）
- 目标机：Miyoo Flip，RK3566（4×Cortex-A55），Mali-G52 2EE，640×480，双摇杆、无触屏，Knulli/ROCKNIX（aarch64）

---

## 1. 结论

- 这个包**不是**“单个原生 `.so` 的安卓游戏”，而是 **Unity 2022.3.62f3 + Mono** 的完整运行时。
- 所以 **EapRules 的 bionic loader 路线不适用**；正确路线是 Cuphead PortMaster 移植用的 **`ua_host64`（Unity Android player 直接跑在 Linux ARM64 上）**。
- Flip 是 aarch64，能跑 arm64 库；**1 GB RAM + Unity 2022.3 是主要风险**。
- 关键发现：WorldBox 自带的 `libil2cpp.so` 本身就是一个 **IL2CPP → Mono 的桥**（242 个 `il2cpp_*` 导出 + 141 个 `mono_*` 链接），和 Cuphead 64-bit 的 `mono-arm64` 桥是同一思路。**不需要自己写桥，直接用游戏自带的。**
- 换句话说：**有明确的技术路径，但属于“移植项目”，不是装个 PortMaster 包。**

---

## 2. APK 事实

| 项目 | 值 |
|---|---|
| 文件 | `世界盒子_0.51.4_内置框架版.apk` |
| 大小 | 167.8 MB（解压后约 402 MB，12,692 个条目） |
| 游戏 | WorldBox 0.51.4 |
| 包名 | `com.mkarpenko.worldbox` |
| 主 Activity | `com.unity3d.player.UnityPlayerActivity` |
| 引擎 | Unity **2022.3.62f3** |
| 脚本后端 | **Mono**（`libmonosgen-2.0.so` 18.9 MB） |
| ABI | **仅 `arm64-v8a`**（没有 armeabi-v7a） |
| 程序集 | `assets/Mono/Managed.zip` → 591 个条目，167 个 DLL，解压 56.1 MB |
| 关键 DLL | `Assembly-CSharp.dll` 4.31 MB、`NeoModLoader.dll` 21.55 MB、`mscorlib.dll` 4.41 MB |
| “内置框架” | **NeoModLoader** + 一个 il2cpp→mono 的 shim |
| `libil2cpp.so` | 1.21 MB，**不是真 IL2CPP**；导出 242 个 `il2cpp_*`，依赖 `libmonosgen-2.0.so` |
| `global-metadata.dat` | 200 字节，假文件 |
| 签名 | `META-INF/WORLDBOX.RSA`，非官方重签 |
| 广告 | AppLovin、Facebook Audience、Unity Ads、Firebase |

`libil2cpp.so` 的符号特征：`ExtractMonoIfNecessary`、`InitMono`、`mono_set_dirs`、`mono_set_assemblies_path`、`mono_jit_init_version`、`il2cpp_init`。说明它是“伪装成 IL2CPP 的 Mono 启动器”。

---

## 3. 已生成的目录

```
worldbox-port/
  game/                          # 标准 Unity 运行布局（可直接搬到设备）
    lib/arm64-v8a/
      libmain.so
      libunity.so
      libil2cpp.so               # 自带的 IL2CPP→Mono 桥
      libmonosgen-2.0.so
      libfmod.so
      libfmodstudio.so
      libresonanceaudio.so
      libsqliteX.so
      libdatastore_shared_counter.so
    assets/
      bin/Data/                  # Unity 数据（globalgamemanagers、level*、sharedassets* 等）
      Mono/Managed.zip           # 原包内的程序集压缩包（保留）
      Mono/mono.zip              # 原包内的 Mono 运行时压缩包（保留）
      Mono/mono/                 # 已解压，便于检查
      Master.bank / Master.strings.bank
      mods/
      ...
  work/raw/                      # APK 原始解压（402 MB，可删）
  ref/cuphead.zip                # Cuphead PortMaster 参考包（下载中）
  scripts/
    elf-info.py                  # ELF 依赖/符号检查
    build-layout.ps1             # 从 APK 重建 game/ 布局
    device-check.sh              # 上机环境检查
  REPORT.md
```

`assets/bin/Data/Managed/` 已解压出 167 个 DLL；`assets/bin/Data/Managed/Metadata/global-metadata.dat` 仍是假的 200 字节文件，可忽略。

---

## 4. ELF 依赖（`elf-info.py` 结果）

| 库 | NEEDED |
|---|---|
| `libmain.so` | `liblog.so`、`libm.so`、`libdl.so`、`libc.so`（dlopen `libunity.so` / `libil2cpp.so`） |
| `libunity.so` | `libandroid.so`、`liblog.so`、`libz.so`、`libEGL.so`、**`libmediandk.so`**、`libm.so`、`libdl.so`、`libc.so` |
| `libil2cpp.so` | **`libmonosgen-2.0.so`**、`liblog.so`、`libandroid.so`、`libm.so`、`libdl.so`、`libc.so` |
| `libmonosgen-2.0.so` | `libz.so`、`libdl.so`、`libc.so`、`libm.so`、`liblog.so` |
| `libfmod.so` | `liblog.so`、**`libstdc++.so`**、`libm.so`、`libdl.so`、`libc.so` |
| `libfmodstudio.so` | `liblog.so`、`libfmod.so`、`libstdc++.so`、`libm.so`、`libdl.so`、`libc.so` |

`libunity.so` 里还用到（dlopen / 运行时解析）：`ANativeWindow_*`、`ALooper_*`、`AMediaCodec_*`、`AMediaExtractor_*`、`AMediaFormat_*`、`egl*`、`libGLESv2`、`libvulkan`、`libOpenSLES`、`com/unity3d/player/UnityPlayer`、`Camera2Wrapper`、`AudioVolumeHandler`、`PlayAssetDelivery`、`SoftInputProvider`。

---

### 4.1 游戏代码侧的 Android 依赖

从 `Assembly-CSharp.dll` / `NeoModLoader.dll` 里抽字符串：

- 游戏代码**没有**直接使用 `AndroidJavaClass` / `AndroidJavaObject`；不需要为 WorldBox 写游戏专用的 Java stub。
- 用到的 Unity 跨平台 API：`Input.touchCount`、`Input.touchSupported`、`Input.mousePosition`、`Input.mouseScrollDelta`、`Input.simulateMouseWithTouches`、`TouchScreenKeyboard`、`SystemInfo.systemMemorySize`、`Application.persistentDataPath`、`Application.streamingAssetsPath`、`OnApplicationPause` / `OnApplicationFocus`。
- `NeoModLoader.dll` 带 Mono.Cecil / MonoMod.RuntimeDetour，会做运行时方法替换；这就是为什么它需要一个 IL2CPP→Mono 的桥。移植时建议先剥离它。

---

## 5. 上机方案（Cuphead `ua_host64` 路线）

Cuphead 的 64-bit 移植已经证明：`ua_host64` 可以在 **Miyoo Flip + Knulli** 上跑 Unity 的 Android player（README 明确写了 “Players have run it on Knulli (also on a Miyoo Flip)”）。

目标布局（模仿 Cuphead 的 `arm64/`）：

```
ports/worldbox/
  WorldBox.sh
  arm64/
    ua_host64                    # 从 Cuphead release 取
    android_package.json         # 参照 Cuphead 的改
    lib/
      libmain.so                 # WorldBox 自带（2022.3.62f3）
      libunity.so                # WorldBox 自带
      libil2cpp.so               # WorldBox 自带的 IL2CPP→Mono 桥
      libmonosgen-2.0.so         # WorldBox 自带
      libfmod.so, libfmodstudio.so, libresonanceaudio.so, libsqliteX.so
    assets/                      # WorldBox 的 assets/ 树
    data/                        # 存档/工作目录（空）
```

启动逻辑：
1. `ua_host64` 建立 Android 兼容环境（libhybris / JNI / EGL / OpenSL / ANativeWindow）。
2. 加载 `libmain.so`。
3. `libmain.so` 加载 `libil2cpp.so`（WorldBox 的桥）。
4. 桥初始化 Mono（用 `assets/Mono/mono.zip` 或已解压的 `assets/Mono/mono/`），加载 `libunity.so`。
5. Unity 2022.3 player 读取 `assets/bin/Data/` 和 `Managed/` 程序集，进入游戏。

**和 Cuphead 的区别**：Cuphead 是 2017.4，WorldBox 是 2022.3；host 的 Android API 覆盖面是主要适配点，但 WorldBox 自带桥和 Mono，省掉了最麻烦的部分。

---

## 6. 缺口 / 风险

1. **`ua_host64` 是 2017.4 的 host**：2022.3 新增的 Java 类（`Camera2Wrapper`、`AudioVolumeHandler`、`PlayAssetDelivery`、`SoftInputProvider`）和 Android API 可能缺，需要补 stub。
2. **`libmediandk.so` 是硬依赖**：即使 WorldBox 不播视频，动态链接也必须解析；需要一个 stub 或 host 提供。
3. **`libstdc++.so`**：FMOD 需要；Knulli 上要有（或从 host 的库目录补）。
4. **Vulkan vs GLES**：`libunity.so` 里有 Vulkan 符号，但 NEEDED 没有 `libvulkan`，是 dlopen；Knulli 的 libmali 对 Vulkan 支持有限，**优先强制 GLES**。
5. **1 GB RAM**：Unity 2022.3 + WorldBox 大世界可能 OOM；先跑小地图。
6. **无触屏**：WorldBox 是鼠标/触屏 UI，需要右摇杆指针 + A 点击 + 缩放键。
7. **NeoModLoader 21.55 MB**：先剥离，跑原版；mod 加载器以后再说。
8. **法律**：WorldBox 是付费游戏。本仓库不提供游戏本体、APK 或整合包；
   请自行购买正版，并只在自己的设备上做兼容性移植。

---

## 7. 上机步骤（等设备）

1. 确认 Flip 已刷 **Knulli**（或 ROCKNIX），并且是 **aarch64**。
2. 开启 SSH，确认能 `ssh root@<ip>`。
3. 跑 `scripts/device-check.sh`，收集：
   - `uname -m` / `getconf LONG_BIT`
   - `/lib/ld-linux-aarch64.so.1` 是否存在
   - `libmali` / `libEGL` / `libGLESv2` / `libvulkan`
   - PortMaster 的 `ports` 目录
   - `libSDL2` / `libasound` / `libstdc++`
   - 内存、可用空间
4. 把 `device/ports/WorldBox.sh` 和 `device/ports/worldbox/` 拷到 `/userdata/roms/ports/`。
5. 先单独跑 `ua_host64`（看 usage / 动态链接是否通过），再跑 `WorldBox.sh`：
   ```sh
   cd /userdata/roms/ports/worldbox
   chmod +x ../WorldBox.sh arm64/ua_host64
   ./arm64/ua_host64 ./arm64
   ```
6. 日志：`ports/worldbox/log.txt`、`LD_DEBUG=libs`、`strace -f`（如果设备有）、host 自己的日志。

---

## 8. Cuphead 参考包分析（2026.11.01.2）

解压后关键文件：

- `cuphead/ua_host64`：7.39 MB，aarch64；NEEDED 只有 `libSDL2-2.0.so.0`、`libz.so.1`、`libstdc++.so.6`、`libgcc_s.so.1`、`libc.so.6`、`ld-linux-aarch64.so.1`。
- 自带 **libhybris + bionic 兼容层**，内置 `liblog.so`、`libandroid.so`、`libOpenSLES.so`、`libmediandk.so`、`libvulkan.so`、`libGLESv2` 的 shim。
- 用法：`ua_host64 <gamedir>`。
- 在 `<gamedir>` 下找：
  - 单个 `.apk`（或 `android_package.json`，或 `UA_APK_NAME`）
  - `lib/`（或 `UA_LIBDIR`）：`libmain.so`、`libunity.so`、`libil2cpp.so`
  - `data/`、`files/`、`cache/`、`external/`（必须可写）
- 关键环境变量：
  - `UA_SCRIPTING=il2cpp|mono`
  - `UA_POINTER*`：指针模式（WorldBox 需要）
  - `UA_RENDER_SCALE`、`UA_QUALITY`、`UA_DISPLAY`
  - `UA_UNITY_VERSION`、`UA_UNITY_ARGS`、`UA_MONO_OPTIONS`

**Mono 桥的坑**：host 会找 `libil2cpp.so` 的 `ua_mono_setup` 符号。Cuphead 64-bit 用的是 `setup64/mono64/libil2cpp.so`（244 KB）+ `libmonobdwgc-2.0.so` + class libs。WorldBox 的 shim 没有这个符号，所以**不要走 host 的 Mono 桥路径**；用 `UA_SCRIPTING=il2cpp` 让游戏自带的 shim 跑 Mono。

Reference donor APKs are Unity 2017.4; they are not compatible with WorldBox's 2022.3 data, but they document the host's expected layout.

## 9. 已生成的设备包

```
worldbox-port/device/
  README.md
  ports/
    WorldBox.sh
    worldbox/
      worldbox_hotkey.gptk
      arm64/
        ua_host64
        worldbox.apk
        lib/ data/ files/ cache/ external/
```

大小约 223.8 MB。设备端步骤见 `device/README.md`。

## 10. 原版 Miyoo OS + PortMaster

对原版系统确认了两件事：

- 原版有社区 PortMaster 适配：
  - `chrisj951/MiyooFlipPortMaster`（PyUI 版，端口目录 `/mnt/SDCARD/Roms/PM/`）
  - `Ninoh-FOX/PortMaster-for-Miyoo-Flip`（端口目录 `/mnt/SDCARD/Roms/PORTS/`）
- 原版设备信息（来自 `device_info_Miyoo_Miyoo Flip.txt`）：

```
DEVICE_ARCH=aarch64
DEVICE_HAS_AARCH64="Y"
DEVICE_HAS_ARMHF="Y"
DEVICE_RAM=1
CFW_GLIBC=236
DISPLAY_WIDTH=640
DISPLAY_HEIGHT=480
ANALOG_STICKS=2
```

所以 `ua_host64` 和 WorldBox 的 arm64 库与原版硬件匹配；原版 PortMaster 适配也带了 64 位库。

已生成原版布局：

```
device-stock/
  WorldBox.zip                       # 223.9 MB，PortMaster autoinstall 用
  Roms/PM/WorldBox.sh                # 启动器
  Roms/PM/worldbox/
    port.json
    cover.png
    arm64/ua_host64
    arm64/worldbox.apk
    arm64/lib/...
```

`Roms/PM` 对应 chrisj951 的 PyUI 适配；如果用的是 Ninoh-FOX 的 `Roms/PORTS`，把 `WorldBox.sh` 和 `worldbox/` 移到那边即可（启动器按自身路径定位，不依赖固定目录）。

## 11. 复现

```powershell
# Windows 上重建 game/ 布局
powershell -ExecutionPolicy Bypass -File scripts/build-layout.ps1 `
  -Apk 'C:\Users\wang\Desktop\世界盒子_0.51.4_内置框架版.apk'
```

```bash
# 设备上收集环境
sh scripts/device-check.sh
```

## 12. 上机实测记录

设备：Miyoo Flip，`rk3566-buildroot 5.10.160 aarch64`，2 GB RAM，640×480，Mali-G52，原版 OS + PyUI PortMaster；ADB root 可用，SD 卡 58.2 GB / 25 GB 空闲。

已确认：

- `ua_host64` 能启动：SDL KMSDRM、Mali-G52、GLES 3.2、640×480。
- Unity **2022.3.62f3** 能加载；`libmain` / `libunity` / `libil2cpp` 动态库都能加载，`NativeLoader.load` 成功。
- 游戏自带的 `libil2cpp.so` shim 卡在 **APK assets**：
  - `Context.getAssets on null object` → `Failed to open asset: Mono/mono.zip` / `Mono/Managed.zip`。
  - 宿主没有提供完整的 Java `ActivityThread`/`Context`/`AssetManager`，shim 无法解压 `mono.zip`/`Managed.zip`。
  - 手动把 `mono.zip`/`Managed.zip` 解到 `data/files/mono` 可以绕过解压，但 Mono 仍报 `mscorlib.dll was not found or could not be loaded`（文件确实存在，MD5 也对）；这条 Android/bionic 的 Mono 路径在宿主上不可用。
- 宿主的 Mono 桥路径（目前最有希望的）：
  - `libil2cpp.so` 换成 Cuphead 的 `setup64/mono64/libil2cpp.so`（导出 `ua_mono_setup`），加 `libmonobdwgc-2.0.so`、`libMonoPosixHelper.so`。
  - `UA_SCRIPTING=mono`，`UA_MONO64_MANAGED=<dir>`，`UA_MONO64_RUNTIME` 不设（默认 `libmonobdwgc`）。
  - 宿主日志出现 `[host] scripting: Mono on the IL2CPP player`、`Mono up: 8757 internal calls`。
  - 桥只会加载 **`UA_MONO64_MANAGED` 目录根下的 `*.dll`**；把 167 个 DLL 放进 `Managed/` 子目录时只加载了 1 个（mscorlib），所以当前测试把它们直接放到根目录。
  - 如果 `UnityEngine.CoreModule.dll` 能加载，下一步的风险是 **2022.3 的 libunity 与 2017.4 的 Mono 桥 API 不匹配**；之前的崩溃是 `il2cpp_domain_assembly_open` 里拿到 nil assembly 后进入 `mono_method_signature_checked`。

**App 安装结果（按要求放进 App）**：

```
/mnt/sdcard/App/WorldBox/
  config.json   launch.sh   icon.png   cover.png
  arm64/{ua_host64,worldbox.apk,lib,mono,data}
/mnt/sdcard/Roms/PM/WorldBox.sh      # PortMaster 兼容包装，exec App/WorldBox/launch.sh
```

App 能启动，`ua_host64` 拿到 KMSDRM，Unity 2022.3 渲染了 `nativeRender #1/#2/#3`，但随后在 `LoadingScreen.Awake` 抛：

```
TypeLoadException: Could not resolve type ... System.ReadOnlySpan`1, netstandard, Version=2.1.0.0
BadImageFormatException: Could not resolve field token ... Assembly-CSharp.Config
```

原因：host 的 Mono 桥是 **Mono 5.0.1**，游戏需要 **.NET Standard 2.1 / Mono 6.x**，所以画面停在黑屏/加载页。App 打包本身已完成；剩下的阻塞是 Mono 版本/ABI，不是显示或 App 集成。下一步只有两条：给 host 桥换 Mono 6.x 的 glibc 运行时/class libs，或 patch 游戏自带 Mono 6.13 shim 的 `ExtractMonoIfNecessary`/`mono_set_assemblies_path`。

**2026-12-07 后续：独立包内 Mono 6.12 测试（未改系统）**

- 从 Ubuntu focal arm64 仓库取 **Mono 6.12.0.200** 的 glibc 运行时 + class libs，放进
  `App/WorldBox/arm64/mono612`，运行时为 `lib/libmonosgen-2.0.so`，用
  `UA_MONO64_RUNTIME` 指向它；系统文件没动。
- 结果：`[mono64] Mono runtime ... libmonosgen-2.0.so`、`168 assemblies loaded`、
  `Mono up: 8757 internal calls`；之前 `System.ReadOnlySpan` 的
  `TypeLoadException` **消失**。
- 新阻塞：**2017.4 的 `ua_mono_setup` 桥缺少 2022.3 的完整 IL2CPP API**。
  `libunity.so` 启动后立即跳到空指针：

  ```
  signal 11 (SIGSEGV), pc 0000000000000000
  lr .../libunity.so+0x965cdc
  ```

- 游戏自带的 2022.3 `libil2cpp.so` shim 才是正确的 API，但它仍卡在
  `mscorlib.dll`：host 没有给它真实的 Android `Context`/`AssetManager`，
  它无法解压 `Mono/mono.zip`/`Managed.zip`。

所以下一层不是再换 Mono，而是 **patch 游戏自带的 shim**（或给 host 补
Context/AssetManager）。App 打包和自包含 Mono 6.12 运行时已经就位。

**2026-12-07 继续：patch `libunity.so` 的第一个 null**

- `libunity.so` 在 `0x965cd8` 有一个未初始化的 `dlsym` 函数指针（`blr x8`
  跳到 0）。把这条指令改成 NOP 后，游戏明显往前走了一步：

  ```
  I/Unity: Company Name: mkarpenko
  I/Unity: Product Name: WorldBox
  D/Unity: GL_ARM_rgba8 ... GL_EXT_... (GLES 扩展列表)
  [mono64] Swappy started ...
  ```

- 随后在 `libunity.so+0x958950`（模块/类型注册）里又遇到一个 null
  method pointer，`pc=0`、`lr=libunity.so+0x95c774`。
- 这是 **2017.4 的 IL2CPP→Mono 桥与 2022.3 `libunity` 的 `Il2Cpp`
  结构/方法指针不兼容**，不是单个缺失导出；继续 NOP 会变成 whack-a-mole。
- 原始 `libunity.so` 已备份为 `libunity.orig.so`；App 仍是
  `App/WorldBox`，目前没有稳定可玩的版本。

**第二次 patch：`0x95895c br x2` -> `ret`**

- 第二个 null 实际是 `0x95895c` 的 `br x2`（崩溃时 `x2=0`），不是
  `0x9589e0`。
- patch 后游戏继续到：

  ```
  [fj ...] up: nativeRender #1 -> 1
  [fj ...] up: nativeRender #2 -> 1
  [fj ...] up: nativeRender #3 -> 1
  [fj ...] up: Process.setThreadPriority(... "Loading.Preload", ...)
  ```

  也就是真的开始渲染加载画面了。
- 然后在 `libunity.so+0x962f20` 崩溃，fault addr 是 wild pointer
  （`0x7fd5...e007`），回溯里出现：
  `mono_gchandle_new`、`mono_runtime_invoke`。
- 这是 **2017.4 桥的 `Il2Cpp` 结构 / Mono handle ABI 与 2022.3 `libunity`
  不兼容**。继续 NOP 是 whack-a-mole，不能得到稳定版本。
- 当前 `libunity.so` = patched3（`0x965cd8` NOP、`0x9589e0` ret、
  `0x95895c` ret），原版保留为 `libunity.orig.so`。



---

## 最终结果（2026-12-07）：游戏已跑起来

**结论：WorldBox 0.51.4 在 Miyoo Flip 上可以玩。** 640x480，指针/触摸操作，
20-28 fps；首次加载约 2-3 分钟。音频暂时没有。

关键突破（按顺序）：

1. **用游戏自带的 `libil2cpp.so`**（1.2 MB 的 2022.3 `ua_mono_setup` 桥），
   不再用 Cuphead 2017.4 的桥；游戏自带 `libmonosgen-2.0.so`（18.5 MB）。
2. **预解压两个 zip**，绕过 Android `AssetManager`：
   - `assets/Mono/mono.zip` -> `data/files/mono/`（lib + config）
   - `assets/Mono/Managed.zip` -> `data/external/mono/`（167 个 DLL）
   桥的 `ExtractMonoIfNecessary` 看到 `<external>/mono` 是目录就跳过解压。
3. **`data/files/mono/lib/mono/4.5/` 放同一套 DLL**（mscorlib 等），
   对应 `mono_set_dirs(<external>/mono/lib, <external>/mono/mono)`。
4. **APK 所有 assets 以 store 方式重打包**（`work/worldbox-stored.apk`）。
5. **`android_package.json` 是决定性的**：`"source": "apk"` 让 ua_host 使用真正的
   versionName（0.51.4）、targetSdk（<=33）和 manifest meta-data，并**允许 Swappy
   运行**。WorldBox 开了 Unity 的 Optimized Frame Pacing；Swappy 被关掉时
   Unity 2021.3+ 渲染几帧后**直接停住**——之前 "LOADING 永远不动" 就是这个原因
   （约 118 帧后画面冻结）。
6. **`lib/` 里不能留 glibc 版 Mono 库**。宿主会把 `lib/` 里每个 `.so` 预注册成
   插件；残留的 6.12 `libmono-native.so` 会让游戏自带的 bionic
   `libmono-native.so` 加载失败，`System.IO.File.Exists` 抛
   `DllNotFoundException`。现在 `lib/` 只有 APK 自带的 9 个库。

最终日志：

```
I/Unity: ApplicationInfo com.mkarpenko.worldbox version 0.51.4
I/Unity: 133: Loading finished = 58.0187
[fps] 22.5 fps ...
```

## 已知问题

- **没有声音**：`MusicBox` 在 `FMOD.Studio.System.create` 报 `ERR_INTERNAL`。
  FMOD 的 Android 库能加载，但宿主的 FMOD/OpenSL 输出在这个组合下没起来。
- 首次启动慢（建 stats 数据库 + 预载资源），约 2-3 分钟；之后
  `data/external/stats.s3db` 已存在会快一些。
- 启动时游戏会弹出控制台/日志窗口（FMOD/Discord/Steam 的错误），按 **Y** 关闭。
- Discord/Steam 不存在（和 PC 上没装一样），游戏会自己 catch。

## 复现

- `scripts/build-mono-files.py`：从 `assets/Mono/*.zip` 生成 `data/files/mono`
  和 `data/external/mono`。
- `scripts/build-app-tree.py`：从 `game/` + `work/worldbox-stored.apk` 组装
  `device-stock/App/WorldBox/arm64`。
- 启动器 `device-stock/App/WorldBox/launch.sh`：指针/键位映射见文件注释。


---

## 补充（同日晚）：控制台 & 声音

### 启动不再自动弹控制台

- 游戏在出错时通过 `LogHandler.openConsole()` 自动显示控制台。
- 用 `scripts/patch-console.py` 把 `LogHandler.openConsole` 的第一条指令改成
  `ret`，错误只写日志，不再弹窗；游戏内按 **Y**（grave）仍可手动开关。
- `Assembly-CSharp.dll` 在两处（`data/external/mono` 和
  `data/files/mono/lib/mono/4.5`）都换成了打过补丁的版本。

### 声音（FMOD）已通

两个 `ua_host64` 的二进制补丁（脚本在 `scripts/`）：

1. `patch-fmod-jni.py`：宿主把 `org.fmod.FMOD.init` 注册成
   `(Landroid/content/Context;)V`，而 Unity 的 Android 代码按
   `(Ljava/lang/Object;)V` 查找，永远匹配不上。就地把这一条 JNI 签名改掉。
2. `patch-host-jnionload.py`：宿主启动时会把 `lib/*.so` 全部预加载（用于
   DllImport 映射），但不调用 `JNI_OnLoad`；之后 `System.loadLibrary("fmod")`
   看到“已加载”又跳过 `JNI_OnLoad`，FMOD 拿不到 JavaVM，
   `FMOD.Studio.System.create` 报 `ERR_INTERNAL`。把 `load_library()` 里
   `cbz x23, ...`（`had` 判断）改成无条件 `b ...`（`0x31f5c`），预加载过的库
   也会调用 `JNI_OnLoad`。

音色库：WorldBox 从 `file:///android_asset/Master.bank` /
`Master.strings.bank` 加载；`ua_host` 会把 `file:///android_asset/<name>`
映射到 APK 旁边的 `assets/<name>`，所以把两个 bank 从 APK 里复制到
`arm64/assets/`。

日志验证：

```
[host] fmod JNI_OnLoad -> 0x10006
[host] fmodstudio JNI_OnLoad -> 0x10006
[host] loadLibrary(fmod): ok
[so] dlopen(libOpenSLES.so, 0x1) -> ...
```

`MusicBox` 不再报错，音乐和音效通过 OpenSL ES -> SDL/ALSA 播放。

最终安装包布局（`device-stock/App/WorldBox`，约 603 MB）：

```
arm64/ua_host64          # 上述两个补丁
arm64/lib/*.so           # APK 自带库（含 libfmod/libfmodstudio/libresonanceaudio）
arm64/assets/*.bank      # Master.bank + Master.strings.bank
arm64/data/files/mono    # mono.zip 解压
arm64/data/external/mono # Managed.zip 的 167 个 DLL（Assembly-CSharp 已去控制台）
arm64/android_package.json
```


---

## 补充：Start+Select 强制退出、Mod 说明、内存提示

### Start+Select 强制退出

- 游戏本身没有退出界面，用 PortMaster 自带的 `gptokeyb2` 做热键。
- `gptokeyb2` 的默认热键就是 **Back(Select) + Start**（源码
  `state.c: set_hotkey(GBTN_BACK)` + `is_pressed(GBTN_START)` → `process_kill()`）。
- `launch.sh` 在启动 `ua_host64` 前运行：
  ```sh
  LD_LIBRARY_PATH=<PortMaster目录> gptokeyb2 ua_host64 -X &
  ```
  不传 `-c`，所以它不映射任何按键，只监听退出热键；游戏退出后脚本再把它杀掉。
- 热键触发后 `ua_host64` 被 kill，`runmiyoo` 自动重启 MainUI。

### Mod（自带 NeoModLoader）

- 包内自带 **NeoModLoader (NML)**：`NeoModLoader.dll` +
  `data/external/nml/`（`NML/CompiledMods`、`Assemblies`、编译记录）。
- 安装：把 mod 文件夹放到
  `App/WorldBox/arm64/data/external/mods/`（每个 mod 一个文件夹，含 `mod.json`，
  可带 `code/*.cs` 或 `.dll`、资源），重启游戏即可；代码 mod 编译到
  `nml/NML/CompiledMods/`，开关/配置在 `data/external/mods_config/`。
- 游戏内 NML 的 Mods 菜单可启用/禁用和看日志。

### 说明与内存

- App 目录加了 `操作说明.txt` / `instructions.txt`（同样的内容），
  包含完整键位、Start+Select 退出、mod 安装和注意事项。
- 这是测试版；实测 RSS 约 700–850 MB，**1 GB 内存的机器可能不够**
  （卡顿或被 OOM 杀掉），建议 2 GB。


---

## 性能优化（2026-12-10）

### 测量

- 原厂限制：CPU scaling_max_freq = 1104000（1.104 GHz，硬件表最大 1.992 GHz），
  governor ondemand；GPU devfreq simple_ondemand（200-400 MHz）；DDR dmc_ondemand（780 MHz）。
- 同一重场景：原厂 18.5 fps（54 ms/帧）；CPU 1.6-1.992 + GPU 900 + DDR 1056 →
  30-34 fps（29-33 ms/帧）。
- 线程占用：UnityMain ~54-73%，UnityGfxDeviceW ~41-52%，Job.Worker 0 ~15%；
  不是系统级 CPU 饱和，是主线程 + 渲染线程。
- 温度 44-47°C，RSS ~820 MB，swap 用 ~113 MB。

### 结论

- **GPU 频率是关键**：GPU 200-400 MHz 时 18.7 fps；800-900 MHz 后到 30+。
- CPU 1.6 GHz 与 1.992 GHz 差距很小（29.6 vs 29.9）；用 RK3566 额定的 **1.8 GHz**。
- DDR 1056 MHz 把 27 fps 拉到 30.4 fps。
- 游戏自带 ps_lock_30 选项（设置里的 30 FPS limit）；关掉后目标 60 fps，
  实测重场景 ~34 fps。
- 首次加载 124 s → 58-80 s（UA_GL_PROGCACHE=1/shader cache + stats DB 复用）。

### 启动脚本

launch.sh 在启动前设置（退出时恢复）：

`sh
CPU: performance, max 1800000      # 原厂 1104000
GPU: performance, max 800000000    # 原厂 200-400M 自动
DDR: performance                    # 1056 MHz
UA_THREAD_PRIORITY=1
UA_GL_PROGCACHE=1
UA_FRAME_RATE=60
`

rontend_cap.sh 在 governor=performance 时自动跳过它的 1.104 GHz 限制。

### 注意

- 脚本必须是 **LF**：Windows 的 io.open(...,'w')/PowerShell 会写成 CRLF，
  设备上 sh 报 syntax error near unexpected token 'do\r'，cmd 静默失败。
  本次就是因为 launch.sh 变 CRLF 导致 handoff 一直不起游戏。
