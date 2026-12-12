# WorldBox on Miyoo Flip — device package

This folder is the PortMaster layout for the first on-device test:

```
ports/
  WorldBox.sh                 # launcher
  worldbox/
    arm64/
      ua_host64               # Cuphead port's Unity-Android host (aarch64)
      worldbox.apk            # your WorldBox 0.51.4 APK, unchanged
      lib/                    # the APK's arm64 libs, same files
      data/ files/ cache/ external/   # the host's writable dirs
    worldbox_hotkey.gptk      # only the Select+Start exit hotkey
```

## Copy to the Flip

The card's PortMaster folder on Knulli is usually `/userdata/roms/ports`
(over the network: `share/roms/ports`). Copy the two items:

```
ports/WorldBox.sh
ports/worldbox/
```

Keep the `arm64/` folder name: the launcher passes that folder to `ua_host64`.
Also make the launcher executable (copying over SMB can drop the bit):

```sh
chmod +x /userdata/roms/ports/WorldBox.sh
```

## First run

1. In a shell on the Flip (or over SSH), make the host executable:
   ```sh
   cd /userdata/roms/ports/worldbox/arm64
   chmod +x ua_host64
   ```
   If you want to test **without PortMaster's launcher**, run the host directly:
   ```sh
   cd /userdata/roms/ports/worldbox
   ./arm64/ua_host64 ./arm64
   ```
   (`ua_host64` takes the game folder as its only argument.)
2. Run it directly for the first test, so the log is in front of you:
   ```sh
   cd /userdata/roms/ports/worldbox
   ../WorldBox.sh
   ```
   or just launch **WorldBox** from the Ports menu.
3. The log is `ports/worldbox/log.txt`.

## What the host is doing

- It reads `arm64/worldbox.apk` (a single `.apk` in the folder is enough; no
  `android_package.json` needed).
- It loads `lib/libmain.so`, `libunity.so`, `libil2cpp.so`, `libmonosgen-2.0.so`
  and provides the Android/bionic/EGL/OpenSL layer from libhybris.
- WorldBox's `libil2cpp.so` is an IL2CPP→Mono shim; `UA_SCRIPTING=il2cpp` tells
  the host not to look for its own `ua_mono_setup` bridge.
- The shim unpacks `assets/Mono/mono.zip` and `Managed.zip` into the host's
  writable `files/` dir on first start. That dir must be writable.

## Knobs to try if it starts but the screen/input is wrong

All are environment variables in `WorldBox.sh`:

| Variable | What it does |
|---|---|
| `UA_SCRIPTING=il2cpp` | use the game's own shim (default in the launcher) |
| `UA_POINTER=1` | enable pointer mode (WorldBox needs a mouse) |
| `UA_POINTER_BUTTONS="a:left"` | map the A button to a left click |
| `UA_POINTER_SPEED=600` | pointer speed in px/s |
| `UA_POINTER_TOGGLE="select"` | toggle pointer mode with Select |
| `UA_POINTER_HIDE=1` | hide the host-drawn cursor |
| `UA_RENDER_SCALE=0.75` | render smaller and scale up (helps a 1 GB Flip) |
| `UA_QUALITY=0` | lower Unity quality |
| `UA_DISPLAY=sdl` / `fbdev` | force the display path |
| `UA_GL_REC=...` | GL tracing if the screen stays black |

## If something is missing

- `libstdc++.so` (FMOD asks for it, the host has `libstdc++.so.6`):
  ```sh
  ln -sf /usr/lib/libstdc++.so.6 /userdata/roms/ports/worldbox/arm64/lib/libstdc++.so
  ```
- `libmediandk.so` / `libandroid.so` / `liblog.so`: the host carries shims; if
  the loader still complains, check `log.txt` for the exact name.
- 1 GB RAM: start with a small world. Unity 2022 + WorldBox can exhaust memory
  on large maps.

## Legal

The APK is the user's own copy of a paid game (and a community repack with
NeoModLoader). Do not redistribute it. This package contains no game data other
than that APK.
