#!/usr/bin/env python3
p = "/mnt/d/wendang/默认项目/ds-port/REPORT.md"
s = open(p, encoding="utf-8").read()
anchor = "- **启动交接**：启动前最多等 3 秒"
add = """- **一个自找的 bug**：把 `exitwatch.py` 改成按设备名找手柄时，路径拼成了 `/dev/event5`
  （少了 `input/`），于是它一直打不开节点、空转重试，Select+Start 自然没反应。已修正为
  `/dev/input/event5`，并实测 `fd 3 -> /dev/input/event5`、`wchan=evdev_read`。
- **启动交接**：启动前最多等 3 秒"""
assert anchor in s
s = s.replace(anchor, add, 1)
open(p, "w", encoding="utf-8").write(s)
print("ok")
