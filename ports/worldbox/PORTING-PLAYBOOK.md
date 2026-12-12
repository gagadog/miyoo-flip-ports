# 移植速查（WorldBox 项目经验）

这是本次 WorldBox 移植整理出的“下次直接用”的清单。
完整的可复用 skill 在：

```
~/.config/opencode/skills/unity-android-port/
  SKILL.md
  references/gotchas.md
  references/worldbox-0.51.4-case.md
  scripts/            # IL/ELF/补丁工具
```

（OpenCode 里可以直接 `skill unity-android-port` 加载；新会话会自动看到它。）

---

## 新游戏：先做这 6 件事

1. **判断类型**：`libil2cpp.so` 小（1–2 MB）+ `assets/bin/Data/Managed` →
   Mono/假 il2cpp，用游戏自带桥；`libil2cpp.so` 20+ MB + 正常
   `global-metadata.dat` → 真 IL2CPP，走 `pmu apk --il2cpp`，别用本路线。
2. **APK 全 assets store 重打包**（ua_host 的读取器不处理 deflate assets）。
3. **写 `android_package.json`**：`"source": "apk"` + 真实 `version_name` +
   `target_sdk`（≤33）。**不写就会 Swappy 关闭 → 2021.3+ 渲染几帧后冻结。**
4. **`lib/` 只放 APK 自带库**。任何自己塞的 glibc Mono 库都会破坏游戏自带的
   bionic `libmono-native.so`。
5. Mono 游戏：`mono.zip` → `data/files/mono`，`Managed.zip` → `data/external/mono`
   （平铺），BCL 再放一份 `data/files/mono/lib/mono/4.5/`。
6. 先用 `shot.req` 截图确认画面，再看 `run.log`。

## 关键环境变量（WorldBox 用的）

```sh
UA_SCRIPTING=il2cpp                 # 用游戏自带的 il2cpp→Mono 桥
UA_POINTER=1                        # 鼠标模式（触摸游戏用 UA_POINTER=touch）
UA_POINTER_MOVE=lstick
UA_POINTER_SCROLL=rstick            # 右摇杆 = 滚轮
UA_POINTER_BUTTONS="a:left,b:right"
UA_KEYMAP="up:up,down:down,left:left,right:right,start:space,select:tab,x:h,y:grave"
```

## 三个补丁（WorldBox 专用，位置/偏移换版本要重找）

| 脚本 | 作用 |
|---|---|
| `scripts/patch-console.py` | `LogHandler.openConsole` → `ret`，错误不再弹控制台 |
| `scripts/patch-fmod-jni.py` | `org.fmod.FMOD.init` JNI 签名 → `(Ljava/lang/Object;)V` |
| `scripts/patch-host-jnionload.py` | 预加载库也调 `JNI_OnLoad`（FMOD 必需） |

FMOD 还需要把 `Master.bank` / `Master.strings.bank` 放到 `arm64/assets/`。

## 调试入口

```sh
# 看画面
adb shell 'touch /mnt/sdcard/App/WorldBox/arm64/shot.req'
adb pull /mnt/sdcard/App/WorldBox/arm64/shot-1.ppm

# 看日志
adb shell 'tail -50 /mnt/sdcard/App/WorldBox/run.log'
# 关键字： [host] [fj] [so] [plugins] [fps] [hitch]
```

原厂系统 handoff：写 `/tmp/cmd_to_run.sh`（**LF**），kill MainUI（通常两次），
`runmiyoo.sh` 会执行它再重启 MainUI；命令执行完会删掉 cmd 文件。

## 坑速查

| 现象 | 处理 |
|---|---|
| LOADING 冻结（~118 帧） | `android_package.json`（source apk） |
| `DllNotFoundException libmono-native.so` | 清 `lib/` 里的 glibc Mono 库 |
| `mscorlib not found` | BCL 放 `files/mono/lib/mono/4.5/` |
| `missing assembly external/mono/X.dll` | DLL 平铺到 `external/mono` |
| `KeyNotFoundException 'language'` | `version_name` 给 `0.51.4`（或 patch `AssetManager.add`） |
| 自动弹控制台 | patch `openConsole` |
| FMOD `ERR_INTERNAL` | JNI 签名 + JNI_OnLoad 补丁 |
| FMOD `Bus not found` | bank 放 `<root>/assets/` |
| Start+Select 无效 | gptokeyb2 在游戏起来 4 秒后启动 |
| 截图是旧画面 | 别信 `/dev/fb0`，用 `shot.req` |

详细日志/根因见
`~/.config/opencode/skills/unity-android-port/references/gotchas.md`。
