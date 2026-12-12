# Miyoo Flip Game Ports · Notes / Scripts / Releases

[中文](README.md) | [English](README.en.md)

Game ports for the **Miyoo Flip** (RK3566, 640×480, stock firmware):
porting notes, build/patch scripts, launchers, and downloadable
"no game data" release packages.

> **This repository contains no game builds, APKs, game assets, engine
> libraries, or decompiled code.** To run a port you must own the game and
> supply the files listed in each package's `README-必读.txt` (BYO readme).
> See [docs/BYO-FILES.en.md](docs/BYO-FILES.en.md).

## Ports: source → release

**Every port is playable except bit Dungeon II (feasibility study only).**
**Game Dev Story still has some UI/text issues**; the others, including
Dungeon Squad, are fine.

| Game | Version / engine | Status | Source | Release (no game data) | You must provide |
|---|---|---|---|---|---|
| **Dungeon Maker** | 1.11.32 · Unity 2021.3 IL2CPP | ✅ Playable | [`ports/dungeon-maker`](ports/dungeon-maker) | [dungeon-maker-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/dungeon-maker-v0.1.0) · [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/dungeon-maker-v0.1.0/dungeon-maker-skeleton-v0.1.0.zip) | Purchased APK + `ua_host64` |
| **Dungeon Squad** | 1.08.12 · Unity 2021.3 IL2CPP | ✅ Playable | [`ports/dungeon-squad`](ports/dungeon-squad) | [dungeon-squad-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/dungeon-squad-v0.1.0) · [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/dungeon-squad-v0.1.0/dungeon-squad-skeleton-v0.1.0.zip) | Purchased APK + `ua_host64` |
| **Dungeon Village 2** | 1.2.6 EN / 1.6.0 CN · Unity 2018.4 / 2022.3 | ✅ Playable | [`ports/kairosoft/dungeon-village-2`](ports/kairosoft/dungeon-village-2) | [dungeon-village-2-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/dungeon-village-2-v0.1.0) · [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/dungeon-village-2-v0.1.0/dungeon-village-2-skeleton-v0.1.0.zip) | Purchased APK + `ua_host64` + CJK font |
| **Game Dev Story** | 2.0.9 CN / 2.6.9 / 2.7.2 · Unity 2018.4 / 2022.3 | ✅ Playable (some UI/text issues) | [`ports/kairosoft/game-dev-story`](ports/kairosoft/game-dev-story) | [game-dev-story-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/game-dev-story-v0.1.0) · [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/game-dev-story-v0.1.0/game-dev-story-skeleton-v0.1.0.zip) | Purchased APK + `ua_host64` + CJK font |
| **Beastie Bay** | 2.3.4 EN / 2.3.7 CN · Unity 2021.3 / 2022.3 | ✅ Playable | [`ports/kairosoft/beastie-bay`](ports/kairosoft/beastie-bay) | [beastie-bay-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/beastie-bay-v0.1.0) · [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/beastie-bay-v0.1.0/beastie-bay-skeleton-v0.1.0.zip) | Purchased APK + `ua_host64` + CJK font |
| **WorldBox** | 0.51.4 · Unity 2022.3 Mono | ✅ Playable | [`ports/worldbox`](ports/worldbox) | [worldbox-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/worldbox-v0.1.0) · [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/worldbox-v0.1.0/worldbox-skeleton-v0.1.0.zip) | Purchased Mono APK + `ua_host64` |
| **Elona+** | 2.335 · SDL3 | ✅ Playable | [`ports/elona-plus`](ports/elona-plus) | [elona-plus-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/elona-plus-v0.1.0) · [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/elona-plus-v0.1.0/elona-plus-skeleton-v0.1.0.zip) | Elona+ 2.335 data (freeware) |
| **Sword and Fairy 3** (PAL3) | OpenPAL3 · Rust / Vulkan | ✅ Playable (ongoing) | [`ports/pal3`](ports/pal3) | [pal3-v0.1.0](https://github.com/gagadog/miyoo-flip-ports/releases/tag/pal3-v0.1.0) · [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/pal3-v0.1.0/pal3-skeleton-v0.1.0.zip) | Legit PAL3 data + Rust toolchain |
| **bit Dungeon II** | 3.56 · Adobe AIR | 🧪 Feasibility only (not portable) | [`ports/bit-dungeon-2`](ports/bit-dungeon-2) | [bit-dungeon-2-v0.1.0-notes](https://github.com/gagadog/miyoo-flip-ports/releases/tag/bit-dungeon-2-v0.1.0-notes) · [zip](https://github.com/gagadog/miyoo-flip-ports/releases/download/bit-dungeon-2-v0.1.0-notes/bit-dungeon-2-notes-v0.1.0.zip) | Steam / Android copy (research only) |

> Full list: [docs/RELEASE-LIST.md](docs/RELEASE-LIST.md).
> Detailed porting notes are currently mostly in Chinese; this file is the
> English overview.

## What is in a release / what is not

**Included (written by me or redistributable):**

- `launch.sh`, `config.json`, `port.json`, `exitwatch.py`
- Build / unpack / repack / patch scripts (Python, shell, assembly)
- Porting notes, troubleshooting logs, instructions
- MIT / CC BY-NC licenses and third-party notices

**Never included (not in the repo, not in releases):**

| Category | Examples |
|---|---|
| Game packages | `game.apk`, `work-original.apk`, any version of the APK |
| Game assets | `assets/bin/Data/*`, `data.unity3d`, Addressables bundles, textures, fonts, audio |
| Engine / native libs | `libil2cpp.so`, `libunity.so`, `libmain.so`, `libmonosgen-2.0.so`, `libCore.so` |
| Decompiled output | Il2CppDumper `.cs` files, `dump.cs`, `global-metadata.dat` |
| Third-party runtimes | `ua_host64` ([portmaster-unity](https://github.com/wild1walker/portmaster-unity), MIT), Adobe AIR runtime, Il2CppDumper binaries |
| Game icons / screenshots | Any `icon.png`, `*.ppm`, `*.png` taken from a game |

## Installing a port (general flow)

1. Download the matching `*-skeleton-*.zip` from Releases and extract it to
   your SD card. Stock firmware: `/mnt/SDCARD/App/<Game>/`; Ports systems:
   `/roms/ports/`, `/storage/roms/ports/`, `/mnt/mmc/ROMS/Ports/`, etc.
2. **Buy the game** and obtain the APK / data from the official source.
3. Follow `README-必读.txt` in the package to place the APK and `ua_host64`.
   `ua_host64` source and build steps: [docs/UA-HOST.en.md](docs/UA-HOST.en.md)
   (upstream [wild1walker/portmaster-unity](https://github.com/wild1walker/portmaster-unity), MIT).
4. Restore execute bits on the device (exFAT does not keep them):

   ```sh
   chmod +x launch.sh bin/* 2>/dev/null
   ```

5. Launch from the App list / Ports menu. Logs go to `run.log`.

## Repository layout

```text
miyoo-flip-ports/
├─ docs/
│  ├─ PORTING-GUIDE.md        # full APK → Ports walkthrough (20 KB)
│  ├─ LEGAL.md                # copyright boundaries / takedown
│  ├─ BYO-FILES.md            # what to provide for each game, where to buy
│  ├─ TOOLCHAIN.md            # cross-compiling / debugging
│  ├─ UA-HOST.md              # ua_host64 source (portmaster-unity, MIT) and build
│  └─ ports/                  # per-game notes
├─ ports/
│  ├─ dungeon-maker/          # scripts + launcher shell (no game)
│  ├─ dungeon-squad/          # playable; full troubleshooting history kept
│  ├─ kairosoft/              # DV2 / Game Dev Story / Beastie Bay
│  ├─ worldbox/
│  ├─ elona-plus/
│  ├─ pal3/                   # OpenPAL3 my355 port (GPL-3.0)
│  └─ bit-dungeon-2/          # feasibility report only
└─ tools/
   └─ make-release.ps1        # builds the "no game data" packages
```

## Porting approach (short version)

Full version: [docs/PORTING-GUIDE.md](docs/PORTING-GUIDE.md).

1. **Identify the engine**: `libil2cpp.so` size + `global-metadata.dat` → IL2CPP;
   `assets/bin/Data/Managed` + `libmonosgen-2.0.so` → Mono; `libCore.so` → Adobe AIR.
2. **Treat the APK as a read-only asset container**: Unity 2021+ needs the full
   APK to read `assets/bin/Data`. Repack `game.apk` in **store** mode; extracting
   only `assets/` triggers "Not enough storage space…".
3. **Use the APK's own `lib/`**: do not drop glibc Mono into a bionic game's
   `lib/`; the game's own `libil2cpp.so` / `libmonosgen-2.0.so` is what you need.
4. **Write `android_package.json`**: `source: apk` and the real `version_name` /
   `target_sdk`, or Unity takes a wrong path and hangs on LOADING.
5. **Input via `UA_POINTER` / `UA_KEYMAP`**: touch games use the left stick as a
   cursor and A as a tap; button games map directly.
6. **Quit via an evdev daemon**: `hotkey` / `exitwatch.py` read the pad directly,
   so Start+Select kills even a hung game.
7. **Screenshot before guessing**: `shot.req` / `/dev/fb0` tells you whether you
   are looking at the game or the system loading screen.

## Toolchain

See [docs/TOOLCHAIN.md](docs/TOOLCHAIN.md). Key points:

- Miyoo Flip SDK `aarch64-buildroot-linux-gnu-gcc` (glibc ~2.35)
- Statically link small helpers (hotkey) to avoid device library issues
- Run Unity packages with [`ua_host64`](docs/UA-HOST.en.md); do not treat the APK's
  bionic `.so` files as ordinary glibc libraries

## License

- Code / scripts: **MIT**, see [LICENSE](LICENSE).
- Documentation: **CC BY-NC 4.0**, see [LICENSE-DOCS.md](LICENSE-DOCS.md).
- `ports/pal3`: derived from [OpenPAL3](https://github.com/dontpanic92/OpenPAL3),
  **GPL-3.0**, see `LICENSE-GPL-3.0.txt` in that directory.
- Third-party components and trademarks: see [NOTICE.md](NOTICE.md).

## Disclaimer

This is a personal, non-commercial compatibility project. It is not affiliated
with Miyoo, Kairosoft, GameCoaster, Maxim Karpenko, ano / Elona+,
Softstar / Daewoo, or Kinto Games. All game names, trademarks, and assets
belong to their respective owners. **Please buy the games.**

If a rights holder believes something here is inappropriate, open an issue or
follow [docs/LEGAL.en.md](docs/LEGAL.en.md); the content will be removed after
verification.
