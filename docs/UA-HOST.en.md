# ua_host64: source and build

`ua_host64` is **not** part of this repository and is **not** distributed in any
release. It is the aarch64 build of
[wild1walker/portmaster-unity](https://github.com/wild1walker/portmaster-unity)
(MIT). This file records the source, build steps, and the version used here.

## Upstream

| Item | Value |
|---|---|
| Repository | <https://github.com/wild1walker/portmaster-unity> |
| License | **MIT**, Copyright (c) 2026 wild1walker (see upstream `LICENSE`) |
| Source | `runtime/` (loader / Android shims / fake JNI / media / host) |
| Output | `runtime/host/out/arm64/ua_host`, usually renamed `ua_host64` |
| Purpose | Loads Unity's Android player (`libmain` / `libunity` / `libil2cpp`) on glibc ARM64 Linux, providing a hybris-style loader + fake JNI + Android framework shims |
| Upstream note | No Unity or game files are included; players bring their own game |

The upstream [Cuphead port](https://github.com/wild1walker/portmaster-cuphead)
is the first complete example.

## Build

Upstream builds in Docker (`ua-build-arm64`, Ubuntu 20.04 / glibc 2.31):

```sh
git clone --recurse-submodules https://github.com/wild1walker/portmaster-unity
cd portmaster-unity
runtime/build.sh
# output: runtime/host/out/arm64/ua_host
```

With an existing aarch64 build environment:

```sh
ARCH=arm64 runtime/build.sh
```

The stripped binary is about **2.39 MB**. Rename it to `ua_host64` and place it
in `App/<Game>/arm64/`.

## Version used here

- Upstream snapshot: **main, 2026-11**
- Build: aarch64 / glibc, **unmodified**
- SHA-256: `19e621fea2c2ed1f146f25c62776ab87814b65c2d48f9207cedca417c7becf2c`

```sh
sha256sum ua_host64
```

> If you take `ua_host64` from another PortMaster port (e.g. Cuphead), make sure
> it comes from the same upstream and keep the MIT notice. Do not use netdisk
> dumps, all-in-one packs, or "mod menu" builds.

## Patches in this repository

`ports/worldbox/scripts/patch-fmod-jni.py`, `patch-host-jnionload.py`, etc.
apply **binary patches to the copy on the device**. They do not modify the
upstream source, and this repository still does not distribute `ua_host64`.

- Offsets/strings are for the 2026-11 build; re-locate them after upgrading.
- `patch-fmod-jni.py` changes `org.fmod.FMOD.init` from
  `(Landroid/content/Context;)V` to `(Ljava/lang/Object;)V`.
- These patches only fix compatibility crashes; they do not touch payment, DRM,
  or advertising logic.

## Why the APK's `.so` files cannot be used directly

Unity Android's `libunity.so` / `libil2cpp.so` target **bionic + JNI + Android
Framework** and need `libandroid.so`, `Activity`, `AssetManager`, `EGL`,
`OpenSL`, etc. `ua_host64` provides that Android compatibility layer; a plain
`LD_PRELOAD` shim cannot replace the whole Java/Android framework.

## Upgrade checklist

1. Rebuild upstream `ua_host64`.
2. Check `file` / `readelf -d` (aarch64 + NEEDED).
3. Run a known port (e.g. Dungeon Maker) to the title screen.
4. Re-locate the WorldBox FMOD/JNI patch offsets.
5. Update the SHA-256 in this file.
