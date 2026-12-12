# ua_host64 的来源与构建

[中文](UA-HOST.md) | [English](UA-HOST.en.md)

`ua_host64` **不是本仓库的作品**，也不随本仓库或 Release 分发。
它是 [wild1walker/portmaster-unity](https://github.com/wild1walker/portmaster-unity)
的 aarch64 构建（MIT）。这里只记录来源、构建方法和版本对应关系。

## 上游

| 项目 | 值 |
|---|---|
| 仓库 | <https://github.com/wild1walker/portmaster-unity> |
| 许可证 | **MIT**，Copyright (c) 2026 wild1walker（见上游 `LICENSE`） |
| 源目录 | `runtime/`（loader / android shims / fake JNI / media / host） |
| 产物 | `runtime/host/out/arm64/ua_host`，各移植里通常命名 `ua_host64` |
| 作用 | 在 glibc ARM64 Linux 上直接加载 Unity 的 Android player（`libmain` / `libunity` / `libil2cpp`），用 libhybris 风格 loader + fake JNI + Android shims 顶替 Android 框架 |
| 上游声明 | 仓库不含 Unity 或任何游戏文件；玩家自备游戏 |

上游的 [Cuphead 移植](https://github.com/wild1walker/portmaster-cuphead) 是最早的完整用例。

## 构建

上游推荐在 Docker 里构建（`ua-build-arm64`，Ubuntu 20.04 / glibc 2.31 环境）：

```sh
git clone --recurse-submodules https://github.com/wild1walker/portmaster-unity
cd portmaster-unity
runtime/build.sh
# 产物：runtime/host/out/arm64/ua_host
```

已有 aarch64 构建环境时也可以直接：

```sh
ARCH=arm64 runtime/build.sh
```

产物 strip 后约 **2.39 MB**，就是本仓库各移植里说的 `ua_host64`。
把它改名为 `ua_host64` 放进 `App/<Game>/arm64/` 即可。

## 本仓库使用的版本

- 上游快照：**2026-11 的 `main`**
- 构建：aarch64 / glibc，**未修改**
- SHA-256：`19e621fea2c2ed1f146f25c62776ab87814b65c2d48f9207cedca417c7becf2c`
- 校验：

  ```sh
  sha256sum ua_host64
  ```

> 如果你从别的 PortMaster 移植包（例如 Cuphead）里拿 `ua_host64`，请确认它来自同一上游，
> 并保留 MIT 声明。不要从网盘、整合包或“修改器版”里取。

## 关于本仓库里的补丁

`ports/worldbox/scripts/patch-fmod-jni.py`、`patch-host-jnionload.py` 等是
**对设备上 `ua_host64` 副本做的二进制补丁**，不是对上游源码的修改，也不改变本仓库
不分发 `ua_host64` 的事实。

- 补丁按 2026-11 构建的偏移/字符串写；换上游版本后需要重新定位。
- `patch-fmod-jni.py` 改的是 `org.fmod.FMOD.init` 的 JNI 签名
  （`(Landroid/content/Context;)V` → `(Ljava/lang/Object;)V`）。
- 这些补丁只解决兼容性崩溃，不涉及付费/DRM/广告逻辑。

## 为什么不能把 APK 的 `.so` 直接当普通库

Unity Android 的 `libunity.so` / `libil2cpp.so` 是 **bionic + JNI + Android Framework**
目标，依赖 `libandroid.so`、`Activity`、`AssetManager`、`EGL`、`OpenSL` 等。
`ua_host64` 提供的正是这一层 Android 兼容环境；普通的 `LD_PRELOAD` shim 顶不了整个
Java/Android 框架。

## 版本升级清单

1. 重新构建上游 `ua_host64`。
2. 用 `file` / `readelf -d` 确认 aarch64 和 NEEDED。
3. 跑一个已知移植（如 Dungeon Maker）确认能进标题。
4. 重新定位 WorldBox 的 FMOD/JNI 补丁偏移。
5. 更新本文件的 SHA-256。
