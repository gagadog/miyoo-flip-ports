#!/usr/bin/env python3
p = "/mnt/d/wendang/默认项目/ds-port/REPORT.md"
s = open(p, encoding="utf-8").read()
anchor = "### 8.6 发布"
add = """### 8.5c 退出与启动交接（2026-12-10 夜）

- **强退**：按 PortMaster 标准试过 `gptokeyb2 -X -H select ua_host64`（PortMaster 自带，
  `libinterpose.aarch64.so` 预加载）。在这台机器上它抓到了手柄、输入不受影响，
  但 **热键组合始终不触发**，强退失效；已回退到 `exitwatch.py`（直接读 `/dev/input/event5`
  的原始按键码 314/315 再 kill 宿主）。用 uinput 虚拟手柄发 Select+Start 实测：
  宿主被杀死、`launch.sh` 正常收尾。
- **时钟还原**：`launch.sh` 在任何改动前把 `scaling_governor/min/max` 和 `cpuN/online`
  快照到 `/tmp/ds_freq_orig`，退出时按 governor → min → max → online 的顺序还原。
  实测退出后回到 `ondemand / max=1104000 / cpu2,3 offline`，MainUI 自动回来。
- **启动交接**：启动前最多等 3 秒，让上一个持有者放开 `/dev/dri/card0` 和 `pcmC0D0p`
  （按 `/proc/*/fd` 反查），避免偶发黑屏/无声。
- **桌面清理**：删掉了 `App/DungeonVillage2`（英文版，已有 CN 1.6.0）、`DungeonSquad8`
  （旧 1.08.8）、`Mujin`/`Mujin237`（无 config.json 的残留）、`PAL3-backup-gles`（备份），
  约 863MB。

### 8.6 发布"""
assert anchor in s
s = s.replace(anchor, add, 1)
open(p, "w", encoding="utf-8").write(s)
print("ok")
