$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$assets = Join-Path $root 'release-assets'
$stageRoot = Join-Path $root '.release-stage'
if (Test-Path $assets) { Remove-Item $assets -Recurse -Force }
if (Test-Path $stageRoot) { Remove-Item $stageRoot -Recurse -Force }
New-Item -ItemType Directory -Force -Path $assets | Out-Null

function Write-Readme($dir, $text) {
  [System.IO.File]::WriteAllText((Join-Path $dir 'README-必读.txt'), $text, [System.Text.UTF8Encoding]::new($false))
}

function Add-Common($dir) {
  Copy-Item (Join-Path $root 'LICENSE') $dir -Force
  Copy-Item (Join-Path $root 'LICENSE-DOCS.md') $dir -Force
  Copy-Item (Join-Path $root 'NOTICE.md') $dir -Force
  Copy-Item (Join-Path $root 'README.md') $dir -Force
  Copy-Item (Join-Path $root 'README.en.md') $dir -Force
  Copy-Item (Join-Path $root 'docs\BYO-FILES.md') $dir -Force
  Copy-Item (Join-Path $root 'docs\BYO-FILES.en.md') $dir -Force
  Copy-Item (Join-Path $root 'docs\LEGAL.md') $dir -Force
  Copy-Item (Join-Path $root 'docs\LEGAL.en.md') $dir -Force
  Copy-Item (Join-Path $root 'docs\UA-HOST.md') $dir -Force
  Copy-Item (Join-Path $root 'docs\UA-HOST.en.md') $dir -Force
}

function New-Zip($name, $stage) {
  $zip = Join-Path $assets $name
  if (Test-Path $zip) { Remove-Item $zip -Force }
  Push-Location $stage
  tar.exe -a -cf $zip *
  Pop-Location
  Write-Output "  -> $name ($([math]::Round((Get-Item $zip).Length/1KB,1)) KB)"
}

# ---------------- Dungeon Maker ----------------
$g = 'dungeon-maker'; $s = Join-Path $stageRoot $g
New-Item -ItemType Directory -Force -Path $s | Out-Null
Copy-Item (Join-Path $root 'ports\dungeon-maker') (Join-Path $s 'dungeon-maker') -Recurse -Force
Add-Common $s
Write-Readme $s @'
Dungeon Maker 1.11.32 — 移植外壳 v0.1.0
=========================================

这个包里没有游戏本体、APK、素材或引擎库，只有启动脚本和构建/补丁脚本。

你需要自备（购买正版后从你自己的副本导出）：
  1. Dungeon Maker 1.11.32 APK
     包名 com.GameCoaster.DungeonMaker
     Unity 2021.3.45f2 / IL2CPP / arm64-v8a
     购买：https://play.google.com/store/apps/details?id=com.GameCoaster.DungeonMaker
  2. ua_host64（portmaster-unity 上游的 Unity Android host，不在本包）
     https://github.com/wild1walker/portmaster-unity
  3. 自己的图标（不要用游戏原图）

安装要点：
  - App/DungeonMaker/arm64/ 下放 ua_host64、game.apk、android_package.json、lib/、assets/aa/
  - android_package.json 的 version_name 必须是 1.11.32，source=apk
  - APK 要按 store 方式重打包；Unity 2021 需要完整 APK 的中央目录
  - chmod +x launch.sh

操作：左摇杆移动光标，A 点击，B/Menu 返回，Start+Select 强退。
日志：App/DungeonMaker/run.log

许可：脚本 MIT；文档 CC BY-NC 4.0；游戏与商标归 GameCoaster。
如果权利人认为内容不当，见 LEGAL.md 联系下架。
'@
New-Zip "dungeon-maker-skeleton-v0.1.0.zip" $s

# ---------------- Dungeon Squad ----------------
$g = 'dungeon-squad'; $s = Join-Path $stageRoot $g
New-Item -ItemType Directory -Force -Path $s | Out-Null
Copy-Item (Join-Path $root 'ports\dungeon-squad') (Join-Path $s 'dungeon-squad') -Recurse -Force
Copy-Item (Join-Path $root 'docs\ports\dungeon-squad.md') (Join-Path $s 'DUNGEON-SQUAD-NOTES.md') -Force
Add-Common $s
Write-Readme $s @'
Dungeon Squad 1.08.12 — 移植外壳 v0.1.0
========================================

状态：可玩。包含启动脚本、退出守护、补丁/重打包脚本，以及完整的排错记录。

你需要自备（购买正版后从自己的副本导出）：
  1. Dungeon Squad 1.08.12 APK
     包名 com.GameCoaster.DungeonSquad
     Unity 2021.3.45f1 / IL2CPP / arm64-v8a
     购买：https://play.google.com/store/apps/details?id=com.GameCoaster.DungeonSquad
  2. ua_host64（portmaster-unity 上游，MIT，不在本包）
     https://github.com/wild1walker/portmaster-unity
  3. 自己的图标

安装要点：
  - App/DungeonSquad/arm64/ 下放 ua_host64、game.apk、android_package.json、lib/、assets/
  - android_package.json 的 version_name 必须是 1.08.12，source=apk
  - APK 按 store 方式重打包；保留完整 APK 中央目录
  - 用 scripts/ 里的 catalog 补丁把 Addressables 路径改成 file://
  - chmod +x launch.sh

操作：左摇杆光标，A/X 点击，B/Menu 返回，Start+Select 强退。
日志：App/DungeonSquad/run.log

包里不包含 APK、assets、lib 或任何游戏数据。
早期黑屏问题的排错过程见 DUNGEON-SQUAD-NOTES.md（已解决，保留参考）。

许可：脚本 MIT；文档 CC BY-NC 4.0；游戏与商标归 GameCoaster。
'@
New-Zip "dungeon-squad-skeleton-v0.1.0.zip" $s

# ---------------- Kairosoft: three games ----------------
function New-Kairosoft($id, $title, $gameDir, $byoLines, $extraNote) {
  $s = Join-Path $stageRoot $id
  New-Item -ItemType Directory -Force -Path $s | Out-Null
  $k = Join-Path $s 'kairosoft'
  New-Item -ItemType Directory -Force -Path $k | Out-Null
  Copy-Item (Join-Path $root "ports\kairosoft\$gameDir") (Join-Path $k $gameDir) -Recurse -Force
  Copy-Item (Join-Path $root 'ports\kairosoft\shim') (Join-Path $k 'shim') -Recurse -Force
  Copy-Item (Join-Path $root 'ports\kairosoft\README.md') (Join-Path $k 'README.md') -Force
  Copy-Item (Join-Path $root 'docs\ports\kairosoft.md') (Join-Path $s 'KAIROSOFT-NOTES.md') -Force
  Add-Common $s
  Write-Readme $s @"
$title — 移植外壳 v0.1.0
=========================================

这个包里没有游戏本体、APK、assets、lib、字体或图标。

你需要自备（购买正版后从你自己的副本导出）：
$byoLines
  - ua_host64（portmaster-unity 上游的 Unity Android host，不在本包）
    https://github.com/wild1walker/portmaster-unity
  - 一个你有权使用的 CJK 字体（推荐 OFL 的 Noto Sans CJK / 思源黑体）；
    发布包不含字体，脚本里的 simhei.ttf 只是占位名
  - 自己的图标

安装要点：
  - 按版本改 android_package.json 的 version_name / target_sdk / unity_version
  - 用 repack*.py 在自己的 APK 副本上做 store 重打包
  - 需要中文的版本，用字体补丁把 CJK 字体写进字体资源（先备份 APK）
  - 把 ua_host64、game.apk、lib/、assets/ 按 app/ 里的目录结构放好
  - chmod +x launch.sh

操作：左摇杆移动光标，X 在光标处点击，A 确定，B/Menu 返回，Start+Select 强退。
$extraNote

许可：脚本 MIT；文档 CC BY-NC 4.0；游戏与商标归 Kairosoft。
"@
  New-Zip "$id-skeleton-v0.1.0.zip" $s
}

New-Kairosoft 'dungeon-village-2' 'Dungeon Village 2' 'dungeon-village-2' @'
  - Dungeon Village 2 1.2.6 EN（net.kairosoft.android.bouken2，Unity 2018.4.11f1）
    或 1.6.0 CN（同包名，Unity 2022.3.62f2）
    https://play.google.com/store/apps/details?id=net.kairosoft.android.bouken2
'@ '提示：1.2.6 的 New Game 开始按钮文字可能不显示，点那一行空白处即可。'

New-Kairosoft 'game-dev-story' 'Game Dev Story' 'game-dev-story' @'
  - Game Dev Story 2.0.9 CN（com.leiting.gamedev3，Unity 2018.4.13f1）
    https://play.google.com/store/apps/details?id=com.leiting.gamedev3
  - 或 2.6.9 / 2.7.2（net.kairosoft.android.gamedev3en，Unity 2022.3.62f2）
    https://play.google.com/store/apps/details?id=net.kairosoft.android.gamedev3en
'@ '提示：Game Dev Story 部分 UI/文字可能缺失或排版异常（2.0.9 CN / 2.6.9 / 2.7.2 表现不同）；功能可玩，但不保证完全一致。'

New-Kairosoft 'beastie-bay' 'Beastie Bay / 开拓神秘岛' 'beastie-bay' @'
  - Beastie Bay 2.3.4 EN（net.kairosoft.android.mujin_en，Unity 2021.3.11f1）
    或 2.3.7 CN（同包名，Unity 2022.3.62f2）
    https://play.google.com/store/apps/details?id=net.kairosoft.android.mujin_en
'@ '提示：中文版需要自备完整 CJK 字体；发布包不含字体。'

# ---------------- WorldBox ----------------
$g = 'worldbox'; $s = Join-Path $stageRoot $g
New-Item -ItemType Directory -Force -Path $s | Out-Null
Copy-Item (Join-Path $root 'ports\worldbox') (Join-Path $s 'worldbox') -Recurse -Force
Add-Common $s
Write-Readme $s @'
WorldBox 0.51.4 — 移植外壳 v0.1.0
==================================

这个包里没有游戏本体、APK、assets、lib、字体或截图。

你需要自备：
  1. WorldBox 0.51.4 APK，Mono 构建（不是 IL2CPP）
     包名 com.mkarpenko.worldbox
     Unity 2022.3.62f3
     https://play.google.com/store/apps/details?id=com.mkarpenko.worldbox
     https://store.steampowered.com/app/1206560/
  2. ua_host64（portmaster-unity 上游）
     https://github.com/wild1walker/portmaster-unity
  3. 自己的图标

安装要点：
  - android_package.json 的 version_name 必须是 0.51.4，source=apk，target_sdk=33
  - lib/ 只用 APK 自带的 libmain/libunity/libil2cpp/libmonosgen-2.0/libfmod*
  - BCL 放 data/files/mono/lib/mono/4.5/，游戏 DLL 平铺到 data/external/mono/
  - Master.bank / Master.strings.bank 放 arm64/assets/
  - APK 要 store 重打包；不要只解 assets/
  - FMOD 需要 JNI 签名补丁 + JNI_OnLoad 预加载

操作：左摇杆指针，A 左键，B 右键，右摇杆滚轮，Start+Select 强退。
日志：App/WorldBox/run.log

许可：脚本 MIT；文档 CC BY-NC 4.0；WorldBox 与商标归 Maxim Karpenko。
'@
New-Zip "worldbox-skeleton-v0.1.0.zip" $s

# ---------------- Elona+ ----------------
$g = 'elona-plus'; $s = Join-Path $stageRoot $g
New-Item -ItemType Directory -Force -Path $s | Out-Null
Copy-Item (Join-Path $root 'ports\elona-plus') (Join-Path $s 'elona-plus') -Recurse -Force
Add-Common $s
Write-Readme $s @'
Elona+ 2.335 — 通用 Ports 移植外壳 v0.1.0
==========================================

这个包里没有 Elona 游戏数据、图像、音乐或字体，只有启动/兼容/补丁脚本。

你需要自备：
  - Elona+ 2.335 完整游戏目录（免费软件，不是开源软件）
    作者发布页 / Elona Wiki：https://elona.fandom.com/wiki/Elona%2B
    原版 Elona：https://ylvania.org/elona_e.html
  - 设备上的 PortMaster（可选，用于手柄映射 / gptokeyb）
  - 如果要自己编译：Miyoo Flip SDK / Buildroot aarch64 工具链

安装：
  /storage/roms/ports/Elona Plus.sh
  /storage/roms/ports/Elona Settings.sh
  /storage/roms/ports/elona_plus/     ← 你自己的游戏目录
  chmod +x "Elona Plus.sh" "Elona Settings.sh" elona_plus/launch.sh

首次启动选分辨率/语言/按键；存档在 elona_plus/assets/save/。
日志：elona_plus/log.txt、elona_plus/run.log

许可：脚本 MIT；文档 CC BY-NC 4.0；Elona / Elona+ 归作者 ano / Noa。
'@
New-Zip "elona-plus-skeleton-v0.1.0.zip" $s

# ---------------- PAL3 ----------------
$g = 'pal3'; $s = Join-Path $stageRoot $g
New-Item -ItemType Directory -Force -Path $s | Out-Null
Copy-Item (Join-Path $root 'ports\pal3') (Join-Path $s 'pal3') -Recurse -Force
Copy-Item (Join-Path $root 'docs\ports\pal3.md') (Join-Path $s 'PAL3-NOTES.md') -Force
Add-Common $s
Write-Readme $s @'
仙剑奇侠传三 / OpenPAL3 my355 — 构建脚本 v0.1.0 (GPL-3.0)
==========================================================

这个包里没有游戏数据、模型、贴图、音乐、字体，也没有 yaobow 二进制。

你需要自备：
  - 正版《仙剑奇侠传三》游戏数据
    https://store.steampowered.com/app/1536070/ 或实体光盘
  - OpenPAL3 源码（GPL-3.0）
    https://github.com/dontpanic92/OpenPAL3
  - Rust + aarch64-unknown-linux-gnu target
  - Miyoo Flip SDK（Buildroot 2022.11.3 / gcc 11.3）
  - FFmpeg 7 / libffi（用包里的 build-ffmpeg7.sh / build-libffi.sh 交叉编译）

构建：
  把 my355/ 放回 openpal3/port/my355
  source port/my355/env-cross.sh
  bash port/my355/build-libffi.sh
  bash port/my355/build-ffmpeg7.sh
  bash port/my355/build-yaobow.sh
  bash port/my355/package.sh

注意：原厂系统由 runmiyoo.sh 管理 MainUI，launch.sh 里不要 kill/start MainUI。

许可：本目录脚本衍生自 OpenPAL3，GPL-3.0；游戏与商标归软星 / 大宇。
'@
New-Zip "pal3-skeleton-v0.1.0.zip" $s

# ---------------- bit Dungeon II (notes) ----------------
$g = 'bit-dungeon-2'; $s = Join-Path $stageRoot $g
New-Item -ItemType Directory -Force -Path $s | Out-Null
Copy-Item (Join-Path $root 'ports\bit-dungeon-2') (Join-Path $s 'bit-dungeon-2') -Recurse -Force
Add-Common $s
Write-Readme $s @'
bit Dungeon II 3.56 — 可行性研究 v0.1.0
========================================

结论：在 Miyoo Flip 上不可移植（Adobe AIR + 加固 ABC + 无 arm64 Linux 运行时）。
这个包只有可行性报告，没有 SWF、APK、libCore.so 或任何游戏资源。

你需要自备（仅用于自己的格式分析）：
  - Steam 正版 https://store.steampowered.com/app/331440/
  - 或 Android 正版 air.com.kintogames.bitDungeonIII

替代方案：Shattered Pixel Dungeon、CDDA、Dungeon Crawl Stone Soup。
详见 bit-dungeon-2/FEASIBILITY.md。

许可：文档 CC BY-NC 4.0；游戏与商标归 Kinto Games。
'@
New-Zip "bit-dungeon-2-notes-v0.1.0.zip" $s

# ---------------- checksums ----------------
$lines = Get-ChildItem $assets -File | Sort-Object Name | ForEach-Object {
  $h = (Get-FileHash $_.FullName -Algorithm SHA256).Hash.ToLower()
  "$h  $($_.Name)"
}
[System.IO.File]::WriteAllLines((Join-Path $assets 'SHA256SUMS.txt'), $lines, [System.Text.UTF8Encoding]::new($false))
Remove-Item $stageRoot -Recurse -Force
Write-Output "`nrelease assets:"
Get-ChildItem $assets -File | Select-Object Name,Length | Format-Table -AutoSize
