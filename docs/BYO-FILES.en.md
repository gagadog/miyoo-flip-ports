# Bring Your Own Files (BYO)

**No release contains a game.** For each port, here is what you must provide,
the exact version, and where to buy it legally. Version numbers matter: the
scripts' offsets and paths are written for these builds.

> Buy/download first, keep the original package, then follow the package's
> `README-必读.txt`. Do not use "cracked", "mod menu", or repack "all-in-one"
> builds, and do not redistribute modified APKs.

## 0. Common dependencies

| Dependency | Purpose | Where to get it |
|---|---|---|
| `ua_host64` | ARM64 Linux host that runs Unity Android players (Dungeon Maker / Dungeon Squad / WorldBox / Kairosoft) | Build from [wild1walker/portmaster-unity](https://github.com/wild1walker/portmaster-unity) (MIT); see [UA-HOST.md](UA-HOST.md). Not bundled here. |
| Miyoo Flip SDK / aarch64 gcc | Cross-compile `hotkey` and small helpers | Device SDK / Buildroot 2022.11.3; see [TOOLCHAIN.md](TOOLCHAIN.md) |
| PortMaster controller DB | `gamecontrollerdb.txt` etc. | Your device's PortMaster install |
| Python 3 | Run the `*.py` build scripts | Desktop |
| ADB | Push files, logs, screenshots | Android platform-tools |

## 1. Dungeon Maker 1.11.32

| Item | Requirement |
|---|---|
| Game | **Dungeon Maker** 1.11.32 (2025-10) |
| Package | `com.GameCoaster.DungeonMaker` |
| Engine | Unity 2021.3.45f2, IL2CPP, arm64-v8a |
| Buy | <https://play.google.com/store/apps/details?id=com.GameCoaster.DungeonMaker> |
| You provide | The full APK (not just `assets/`) |
| Key files | `assets/bin/Data/data.unity3d`, `lib/arm64-v8a/libil2cpp.so`, `libunity.so`, `libmain.so` |
| Note | Keep the complete APK; Unity 2021 reads the APK central directory. Repack `assets` in store mode. |

## 2. Dungeon Squad 1.08.12

| Item | Requirement |
|---|---|
| Game | **Dungeon Squad** 1.08.12 |
| Package | `com.GameCoaster.DungeonSquad` |
| Engine | Unity 2021.3.45f1, IL2CPP, arm64-v8a |
| Buy | <https://play.google.com/store/apps/details?id=com.GameCoaster.DungeonSquad> |
| You provide | The full APK |
| Status | Playable |

## 3. Dungeon Village 2

| Version | Package | Engine | Buy |
|---|---|---|---|
| 1.2.6 EN | `net.kairosoft.android.bouken2` | Unity 2018.4.11f1 | <https://play.google.com/store/apps/details?id=net.kairosoft.android.bouken2> |
| 1.6.0 CN | `net.kairosoft.android.bouken2` | Unity 2022.3.62f2 | Same store page (Chinese needs 1.4.4+) |

You provide the full APK of the matching version. The font-replacement scripts
only touch your own copy.

## 4. Game Dev Story

| Version | Package | Engine | Buy |
|---|---|---|---|
| 2.0.9 CN (Leiting) | `com.leiting.gamedev3` | Unity 2018.4.13f1 | <https://play.google.com/store/apps/details?id=com.leiting.gamedev3> |
| 2.6.9 | `net.kairosoft.android.gamedev3en` | Unity 2022.3.62f2 | <https://play.google.com/store/apps/details?id=net.kairosoft.android.gamedev3en> |
| 2.7.2 | `net.kairosoft.android.gamedev3en` | Unity 2022.3.62f2 | Same (current version) |

Status: playable, but some UI/text issues remain (missing text or odd layout
depending on version). See [ports/kairosoft.md](ports/kairosoft.md).

## 5. Beastie Bay

| Version | Package | Engine | Buy |
|---|---|---|---|
| 2.3.4 EN | `net.kairosoft.android.mujin_en` | Unity 2021.3.11f1 | <https://play.google.com/store/apps/details?id=net.kairosoft.android.mujin_en> |
| 2.3.7 CN | `net.kairosoft.android.mujin_en` | Unity 2022.3.62f2 | Same / Japanese `net.kairosoft.android.mujin_ja` |
| 2.3.7 CN (Leiting) | `net.kairosoft.android.mujin_en` | Unity 2022.3.62f2 | Official Chinese store version |

## 6. WorldBox 0.51.4

| Item | Requirement |
|---|---|
| Game | **WorldBox** 0.51.4, **Mono** build (not IL2CPP) |
| Package | `com.mkarpenko.worldbox` |
| Engine | Unity 2022.3.62f3 |
| Buy | <https://play.google.com/store/apps/details?id=com.mkarpenko.worldbox> · <https://store.steampowered.com/app/1206560/> |
| You provide | Official APK (with `assets/Mono/Managed.zip`, `lib/arm64-v8a/libmonosgen-2.0.so`) |
| Note | Needs `ua_host64`. Do not use a "mod menu" build; offsets are for the official APK. |

## 7. Elona+ 2.335

| Item | Requirement |
|---|---|
| Game | **Elona+** 2.335 (freeware, not open source) |
| Where | Author's release page / Elona Wiki: <https://elona.fandom.com/wiki/Elona%2B> · original Elona: <https://ylvania.org/elona_e.html> |
| You provide | The complete `elona_plus` game directory (`graphics/`, `sound/`, data files) |
| Note | This repo only provides the Linux/SDL launcher and patches. |

## 8. Sword and Fairy 3 (PAL3)

| Item | Requirement |
|---|---|
| Game | **Sword and Fairy 3** (Steam / retail CD) |
| Buy | <https://store.steampowered.com/app/1536070/> |
| You provide | The original PAL3 data files |
| Open-source remake | [OpenPAL3](https://github.com/dontpanic92/OpenPAL3) (GPL-3.0) |
| Note | `ports/pal3` scripts are GPL-3.0; build `yaobow` yourself with Rust + an aarch64 toolchain. |

## 9. bit Dungeon II 3.56 (research only)

| Item | Requirement |
|---|---|
| Game | **bit Dungeon II** 3.56 |
| Buy | <https://store.steampowered.com/app/331440/> (Steam); Android `air.com.kintogames.bitDungeonIII` |
| Note | Adobe AIR + protected ABC; not portable today. The release is a feasibility report only (no SWF/APK). |

## Verify you have a legitimate copy

- Obtain it directly from Google Play / Steam / the official site.
- Package name, version, and signature match the official release.
- Avoid builds containing `mod`, `unlocked`, `menu`, `apkmody`, `pdalife`, etc.
- If the version does not match, update the scripts' `version_name` / offsets
  instead of forcing it.
