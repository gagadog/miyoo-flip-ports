# libkairo shim

`libkairo.c` 是 Kairosoft 移植的 IL2CPP → `ua_host64` 胶水层：补字体渲染、
保存路径、JNI 辅助等平台差异，不改游戏逻辑。

## 依赖

- `stb_truetype.h`、`stb_image_write.h`：**public domain / MIT**（stb 单头库），
  仅用于把 CJK 字体渲染成纹理。这里保留原样，方便复现构建。

## 编译

```sh
CC="$MIYOO_SDK/aarch64-rk3566/bin/aarch64-buildroot-linux-gnu-gcc"
"$CC" -O2 -fPIC -shared -I. -o libkairo.so libkairo.c -ldl -lm
```

## 字体

运行时按顺序查找：

```text
/mnt/sdcard/App/Mujin237/arm64/lib/<font>.ttf
/mnt/sdcard/App/Mujin/arm64/lib/<font>.ttf
/mnt/sdcard/App/DungeonVillage2/arm64/lib/<font>.ttf
```

仓库**不附带**任何字体。请放你有权使用的 CJK 字体（推荐 OFL 的
Noto Sans CJK / 思源黑体），不要分发 Windows 自带字体。

## 说明

- 里面的偏移/符号名对应特定版本，换版本要重新用 `nm_*.sh` / `find_xref*.py` 查。
- 不是通用库，只服务这几个 Kairosoft 移植。
