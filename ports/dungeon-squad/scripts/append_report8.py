#!/usr/bin/env python3
import io, os
p = "/mnt/d/wendang/默认项目/ds-port/REPORT.md"
txt = open(p, encoding="utf-8").read()
marker = "在此之前，这个游戏在 Miyoo Flip 上只能以“每秒闪一次”的 trace 模式运行，不适合发布。"
assert marker in txt, "anchor missing"

section = """

---

## 8. 最终结论与修复（2026-12-10）

### 8.1 真正的原因

Mali-G52（Bifrost，驱动 `g13p0-01eac0`）在这台 RK3566 + 这个内核上，
**渲染到纹理 FBO 的 draw 不会落到显存**：整帧的 tile 缓冲只有在对该 FBO 做过一次
“读回”（`glReadPixels` / `glCopyTexSubImage2D`）之后才会被写回。
`glFinish` / `glFlush` 都不够（该 blob 上基本是空操作），
`glTexSubImage2D` 上传后同步、去掉 `GL_MAP_UNSYNCHRONIZED_BIT`、
把 `glInvalidateFramebuffer` 关掉、解除纹理反馈、关 MSAA、
把 RenderTexture 重定向到窗口、在 swap 前整屏回读、在切换目标时整屏回读/整屏 copy —— 全部无效。

用 `ua_host` 源码加开关逐项验证得到的关键数据：

| 做法 | 结果 |
| --- | --- |
| 每个 draw 后回读 1 像素 | 画面**完全正确**，10–14fps |
| 每个 draw 后 `glCopyTexSubImage2D` 1 像素 | 画面**完全正确**，14–16fps（CPU 不等待，单次约 0.65ms） |
| 每个 draw 后 `glFinish` / `glFlush` | 黑 |
| 切换渲染目标时读 1 像素 / 整屏读 / 整屏 copy | 黑 |
| 每 N 个 draw 排空一次（N=8） | 只有 1/N 的精灵，画面残缺 |
| swap 前整屏回读窗口 | 黑 |
| RT 重定向到窗口 + 跳过 blit（± swap 回读） | 黑 |

所以不是游戏、图集、CRC、IAP、版本或显示参数的问题，是该 Mali blob 的 tile 写回缺陷。

### 8.2 采用的修复（host 源码层）

在 `ua_host` 的 GL 层（`gltrace.c`）加了两个开关：

- `UA_GL_KEEPREAD=draw`：每个 draw 之后对该 draw 的 framebuffer 做一次“排空”；
- `UA_GL_KEEPFIX=copy`：排空用 `glCopyTexSubImage2D`（1 像素拷进宿主自己的一张 1×1 纹理），
  纯 GPU 侧、不传数据，比 `glReadPixels` 快约 2.4 倍（1.6ms → 0.65ms）。

另外必须同时开 **`UA_GL_PLAIN=1`**：宿主默认的 `glmemo` 会“省略内容相同的 draw”，
它在“目标其实没有真正写过”的前提下做判断，和上面的排空叠加会把画面吃掉。
（`UA_GL_REC` 也会关掉 `glmemo`，用 REC 也能正确显示，但录帧会加延迟，故不采用。）

`launch.sh` 里：

```sh
export UA_GL_KEEPREAD=draw
export UA_GL_KEEPFIX=copy
export UA_GL_PLAIN=1
```

### 8.3 源码构建

用本地 aarch64 工具链 + Miyoo sysroot 重新编了 `ua_host`（`scripts/build_host.sh`），
顺带打出 loader、android shims、fakejni、media（解码器用 stub，本游戏无视频）。
两处为编译做的改动：

1. libhybris 的 `dso_handle_counters.cpp` 换成 C stub（sysroot 没有 C++ 头文件）；
2. `hooks.c` 里 `__progname` 指向宿主自有的字符串（sysroot 里没有 `program_invocation_name`）。

产物：`build/ua_host_k`（2.1MB，aarch64，stripped），设备上即 `arm64/ua_host64`。

### 8.4 性能

单次排空约 0.65ms（固定开销），与 draw 数成正比：

- 标题页 16 draw/帧 → 约 33fps
- 角色选择 55 draw/帧 → 约 15fps
- 游戏内 20–50 draw/帧 → 约 20–30fps

试过减少 draw 数的办法：`UA_GL_REC=2` 的帧图（2 个 pass、无效 pass 0）、
`UA_GL_MERGE`（该游戏没有可合并的 run，扫描 0 runs），都不能减少 draw 数。
以后若能找到让该 blob 正确写回、或减少 draw 数的办法，去掉这两个开关即可回到 60fps。

### 8.5 发布

`dist/DungeonSquad-1.08.12-Miyoo-Flip.zip` 已用新的 `ua_host64` + 新 `launch.sh` 重新打包。
设备上 `App/DungeonSquad/launch.sh` 同步更新，直接点图标即可。
"""

txt = txt.replace(marker, marker + section, 1)
open(p, "w", encoding="utf-8").write(txt)
print("report updated")
