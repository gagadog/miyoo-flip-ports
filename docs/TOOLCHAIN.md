# 工具链与调试

## 1. 交叉编译（aarch64 / glibc）

Miyoo Flip 原厂系统是 aarch64 + glibc（约 2.34–2.35），不是 musl。
最省事的是用设备 SDK 自带的 Buildroot 工具链：

```sh
# 以 Miyoo Flip SDK 为例（路径按你的环境改）
SDK="$HOME/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566"
CC="$SDK/bin/aarch64-buildroot-linux-gnu-gcc"

# 小工具建议静态链接，避免设备缺库
"$CC" -O2 -static -s -o hotkey hotkey.c
```

本仓库的 `hotkey` 就是用 gcc 11.3（Buildroot 2022.11.3）静态编译的。

### Rust（OpenPAL3）

```sh
rustup target add aarch64-unknown-linux-gnu
source ports/pal3/my355/env-cross.sh
bash ports/pal3/my355/build-yaobow.sh
```

`env-cross.sh` 会处理：

- `CC` / `CXX` / `AR` 指向 Buildroot 工具链
- 用 wrapper 过滤 crate 塞进来的 x86_64 参数
- 把 host 侧 build script 固定为系统 `gcc`

## 2. 运行 Unity APK

Unity Android 游戏不能在 glibc 上直接跑 bionic 的 `.so`。本仓库的几条移植都用
portmaster-unity 的 [`ua_host64`](https://github.com/wild1walker/portmaster-unity)：

- 由它加载 APK 里的 `libmain.so` / `libunity.so` / `libil2cpp.so`
- 通过 `android_package.json` 决定脚本后端、版本、资源路径
- 通过 `UA_*` 环境变量做输入/显示适配

`ua_host64` **不在本仓库**，请从
[portmaster-unity 上游](https://github.com/wild1walker/portmaster-unity) 获取并遵守其
MIT 许可；构建方法和版本校验见 [UA-HOST.md](UA-HOST.md)。

## 3. 分析工具（自行安装，不随仓库分发）

| 工具 | 用途 |
|---|---|
| `apktool` / `aapt2` | 看 Manifest、资源表、版本号 |
| `Il2CppDumper` | IL2CPP 符号 / RVA（只在本地用） |
| `UnityPy` | 检查 `data.unity3d`、AssetBundle、字体 |
| `capstone` | 反汇编 ARM64 片段 |
| `binwalk` | 看 APK/OBB 结构 |
| `unzip` / `zip` | store 方式重打包 |
| `ffmpeg` | 截图转 PNG、录屏 |

示例：

```sh
# 只读地看 APK 里有什么
unzip -l game.apk | head -50

# 看 IL2CPP 导出
readelf -Ws lib/arm64-v8a/libil2cpp.so | grep il2cpp_

# Unity 资源
python -c "import UnityPy; ..."
```

## 4. 设备调试

```sh
# 推文件
adb push App/Game /mnt/SDCARD/App/Game

# 日志
adb shell 'tail -100 /mnt/SDCARD/App/Game/run.log'

# 截图（游戏自己抓帧）
adb shell 'touch /mnt/SDCARD/App/Game/arm64/shot.req'
adb pull /mnt/SDCARD/App/Game/arm64/shot-1.ppm

# framebuffer 直接抓（KMSDRM 下也能用）
adb shell 'cat /dev/fb0' > fb.raw

# 看谁占着显示/音频
adb shell 'for f in /proc/[0-9]*/fd/*; do readlink $f; done | grep -E "dri|pcm"'

# 手柄
adb shell 'cat /proc/bus/input/devices'
```

## 5. 关于脚本里的绝对路径

移植脚本是在作者机器上迭代出来的，里面保留了类似：

```text
/mnt/d/wendang/默认项目/...
D:\wendang\默认项目\...
```

这样的路径。**它们不是依赖，只是当时的工作目录。** 使用前请全局替换成你自己的：

```sh
WORK="$HOME/miyoo-ports"
sed -i "s#/mnt/d/wendang/默认项目#$WORK#g" $(grep -rl '/mnt/d/wendang' .)
```

Windows 侧脚本同理，把 `D:\wendang\默认项目` 换成你的目录即可。

## 6. 常见编译问题

| 现象 | 原因 | 处理 |
|---|---|---|
| `cannot find -lSDL2` | sysroot 里没有 SDL | 用设备 SDK 的 staging，或静态链接 |
| `GLIBC_2.38 not found` | 用了比设备新的工具链 | 换 Buildroot 2022.11 / 设备 SDK |
| `Exec format error` | 编成了 x86_64 | 检查 `file`，确保 aarch64 |
| `Permission denied` | exFAT 不保留 +x | `chmod +x` 或用 `sh script.sh` |
| `#!/bin/sh^M` | CRLF | `dos2unix` / 编辑器改 LF |
