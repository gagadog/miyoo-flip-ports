#!/usr/bin/env python3
"""Add the CPU clock finding to REPORT section 8."""
p = "/mnt/d/wendang/默认项目/ds-port/REPORT.md"
s = open(p, encoding="utf-8").read()
anchor = "### 8.5 发布"
add = """### 8.5 CPU 频率被锁在 1.1GHz（已解除）

原厂系统把 `scaling_max_freq` 锁在 **1104000（1.1GHz）**，governor 是 `ondemand`，
而这颗 RK3566 的 `cpuinfo_max_freq` 是 **1992000（1.99GHz）**；GPU（900MHz）和 DDR（1056MHz）
本来就是 performance/最高频，温度 44°C 也没有降频。

因为逐 draw 的排空是 **CPU 侧** 开销，解除限制后单次排空从 ~0.66ms 降到 ~0.41ms（约 -35%），
整体明显更流畅。`launch.sh` 启动时会把每个核的 `scaling_max_freq` 设成 `cpuinfo_max_freq`
并把 governor 设为 `performance`（失败则忽略）：

```sh
for c in /sys/devices/system/cpu/cpu[0-9]*/cpufreq; do
    [ -r "$c/cpuinfo_max_freq" ] && [ -w "$c/scaling_max_freq" ] && cat "$c/cpuinfo_max_freq" > "$c/scaling_max_freq" 2>/dev/null
    [ -w "$c/scaling_governor" ] && echo performance > "$c/scaling_governor" 2>/dev/null
done
```

另外注意：游戏启动后 `MainUI` 有时仍在后台占 CPU（曾经看到 46%），必要的话在 `launch.sh`
里 `kill` 掉它；本次实测它空闲时为 0%。

### 8.6 发布"""
assert anchor in s
s = s.replace(anchor, add, 1)
open(p, "w", encoding="utf-8").write(s)
print("ok")
