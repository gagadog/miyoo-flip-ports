# Copyright boundaries and takedown

This repository is a **technical notebook + build scripts**, not a game
distribution site. This file explains what is included, what never is, and how
rights holders can contact the maintainer.

## 1. What is included

- My own launchers, build scripts, patch scripts, and analysis scripts
- My own porting notes, troubleshooting logs, device notes
- Redistributable tool sources (e.g. `hotkey.c`)
- Links to official purchase/download pages

## 2. What is never included

| Content | Handling |
|---|---|
| Game APK / OBB / IPA / ROM | Not in the repo or releases |
| `assets/`, `data.unity3d`, Addressables / AssetBundles | Not included |
| `libil2cpp.so`, `libunity.so`, `libmain.so`, `libmonosgen-2.0.so`, `libCore.so` | Not included |
| `global-metadata.dat`, `dump.cs`, Il2CppDumper / UnityPy output | Not included |
| Game textures, fonts, audio, icons, screenshots | Not included |
| Cracked builds, mod-menu builds, ad/IAP bypass patches | Not accepted; such claims were removed from the notes |
| `ua_host64`, Adobe AIR runtime, other third-party binaries | Not included; upstream links provided |
| Piracy / netdisk links | Not included |

Release packages contain only content outside the table above. Every zip has a
`README-必读.txt` that repeats the files the user must provide.

## 3. User obligations

- You must **legally own** the game (purchased, or official freeware).
- Modify only **your own copy**, on **your own device**.
- Do not distribute modified APKs, game data, or all-in-one packages.
- Do not use this repository commercially (docs are CC BY-NC 4.0).

## 4. About the patch scripts

Some scripts repack **your own APK copy**, replace fonts, or adjust
`android_package.json` so a game runs on a 640×480, no-touch, no-Google-services
device.

They:

- do not provide the game;
- do not bypass payment/licensing checks;
- do not provide IAP, ad-removal, or DRM circumvention;
- are for personal compatibility research only.

If such modification is not permitted where you live, do not use them.

## 5. Takedown / correction

If you are a rights holder and believe text, scripts, or screenshots here
infringe your rights:

1. Open an issue titled `TAKEDOWN`, or
2. Contact GitHub user `gagadog` with:
   - the exact file path / link
   - the rights basis
   - the requested action (remove / modify / add attribution)

Verified requests will be handled within 72 hours.

## 6. Disclaimer

Provided "as is", without warranty. Ports can corrupt saves or destabilize a
device. Back up `save/` first.
