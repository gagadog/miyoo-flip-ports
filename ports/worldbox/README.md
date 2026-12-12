# WorldBox 0.51.4 · Miyoo Flip / Knulli 移植源码

**状态：可玩，部分 UI/长时稳定性仍在验证。**
详细记录见 [docs/ports/worldbox.md](../../docs/ports/worldbox.md)。

## 特殊点

- WorldBox 是 **Unity 2022.3.62f3 + Mono**（不是 IL2CPP）。
- 它自带的 `libil2cpp.so` 里塞了一套 **IL2CPP → Mono 的 shim**，
  所以要把 `libmonosgen-2.0.so`、`Managed.zip` 一起带上。
- 通过 `ua_host64` 跑；Flip 是 aarch64，只能用 arm64 的库。
- FMOD 需要 `Master.bank` / `Master.strings.bank` 放到 `arm64/assets/`。

## 目录

```text
ports/worldbox/
├─ scripts/
│  ├─ patch-console.py        # 关掉 LogHandler.openConsole
│  ├─ patch-fmod-jni.py       # 修 org.fmod.FMOD.init 的 JNI 签名
│  ├─ patch-host-jnionload.py # 预加载库也要 JNI_OnLoad
│  ├─ patch-fps60.py          # 60 fps
│  ├─ repack-apk-stored.py    # store 重打包
│  ├─ build-app-tree.py       # 生成设备目录
│  ├─ build-mono-files.py     # 整理 mono BCL/Managed
│  ├─ elf-*.py / ildump.py    # ELF / IL 分析
│  └─ axml-strings.py 等
├─ device/                    # 设备端启动脚本 + gptk
├─ build_cn.py                # 中文构建
├─ cmd_worldbox.sh            # 原厂 handoff / 启动
├─ restore_cpu.sh             # 恢复 CPU 频率/核心
└─ PORTING-PLAYBOOK.md        # 排查清单
```

## 组装（概要）

```text
App/WorldBox/arm64/
├─ ua_host64
├─ game.apk                 # store 重打包
├─ android_package.json     # source=apk, version_name=0.51.4, target_sdk=33
├─ lib/                     # APK 自带：libmain/libunity/libil2cpp/libmonosgen-2.0/libfmod*
├─ assets/
│  ├─ bin/Data/             # 由 APK 提供
│  ├─ Mono/Managed.zip
│  └─ Master.bank / Master.strings.bank
├─ data/ files/ cache/ external/
```

- **`lib/` 只用 APK 自带的那份**，不要塞 glibc Mono。
- BCL 放 `data/files/mono/lib/mono/4.5/`，游戏 DLL 平铺到 `data/external/mono/`。
- `version_name` 必须是 `0.51.4`，否则 `AssetManager.add` 会
  `KeyNotFoundException 'language'`。

## 输入

```sh
UA_SCRIPTING=mono
UA_POINTER=1
UA_POINTER_MOVE=lstick
UA_POINTER_SCROLL=rstick
UA_POINTER_BUTTONS="a:left,b:right"
UA_KEYMAP="up:up,down:down,left:left,right:right,start:space,select:tab,x:h,y:grave"
```

## 已知问题

- 首次加载约 118 帧；`LOADING` 卡住通常是 `android_package.json` 写错。
- `DllNotFoundException libmono-native.so`：`lib/` 里混进了 glibc Mono。
- `mscorlib not found`：BCL 没放到 `files/mono/lib/mono/4.5/`。
- FMOD `ERR_INTERNAL`：JNI 签名 + `JNI_OnLoad` 预加载。
- FMOD `Bus not found`：bank 没放到 `<root>/assets/`。
- Start+Select 无效：用 `device/worldbox_hotkey.gptk` 或 `hotkey` 直接读 evdev。

## 自备

正版 **WorldBox 0.51.4（Mono 构建）** APK + `ua_host64`。
仓库不含 APK、`assets/`、`lib/`、字体或截图。

## 许可

脚本 MIT；WorldBox 与商标归 Maxim Karpenko。
