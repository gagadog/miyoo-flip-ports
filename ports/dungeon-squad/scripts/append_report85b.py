#!/usr/bin/env python3
"""REPORT: the two offline cores + the measured numbers at 4 cores."""
p = "/mnt/d/wendang/默认项目/ds-port/REPORT.md"
s = open(p, encoding="utf-8").read()
anchor = "另外注意：游戏启动后 `MainUI` 有时仍在后台占 CPU"
add = """### 8.5b 4 个核里有 2 个是离线的（已打开）

`/sys/devices/system/cpu/cpu2/online` 和 `cpu3/online` 都是 **0**（系统只开 2 核，`nproc=2`），
而 `present` 是 `0-3`。把这两个核 `echo 1 > online` 之后，`nproc=4`，
每次排空从 ~0.40ms 降到 ~0.33ms，而且游戏的主线程/渲染线程也不再挤在 2 个核上：

| 画面 | 2 核 1.1GHz | 4 核 1.99GHz |
| --- | --- | --- |
| 标题页（16 draw） | 43 fps | **60 fps** |
| 奖励/选人界面（44 draw） | 15–17 fps | **37 fps** |
| 战斗（约 146 draw） | 5 fps | 约 20 fps |

`launch.sh` 里同时打开离线的核并把频率顶到 `cpuinfo_max_freq`。

"""
assert anchor in s
s = s.replace(anchor, add + anchor, 1)
open(p, "w", encoding="utf-8").write(s)
print("ok")
