# 公开前检查清单

> 状态：2026-12-12 已按此清单检查，两个仓库均已公开。保留本文件供以后发版复用。

仓库转为 public 之前的检查项：

## 1. 内容

- [ ] 没有 APK / OBB / ROM / IPA
- [ ] 没有 `assets/`、`data.unity3d`、AssetBundle、`global-metadata.dat`
- [ ] 没有 `libil2cpp.so` / `libunity.so` / `libmain.so` / `libmonosgen-2.0.so` / `libCore.so`
- [ ] 没有 Il2CppDumper / UnityPy 的 dump 输出（`dump.cs` 等）
- [ ] 没有游戏贴图、字体（`.ttf/.otf`）、音频、图标、截图
- [ ] 没有 `ua_host64`、AIR 运行时、Il2CppDumper 等第三方二进制
- [ ] 没有破解/盗版/网盘链接，没有内购/去广告绕过说明

快速检查：

```sh
git ls-files | grep -Ei '\.(apk|obb|so|dll|dex|dat|ttf|otf|png|jpg|bmp|ppm|swf|zip|7z|unity3d|bundle)$'
```

应该没有输出。

## 2. Release

- [ ] 9 个 per-game release 都已上传
- [ ] 每个 release 的 zip 里只有脚本/文档
- [ ] 每个 zip 都有 `README-必读.txt`，写清自备文件
- [ ] `SHA256SUMS.txt` 与 zip 一致

```sh
gh release list
gh release download <tag> --dir /tmp/check
unzip -l /tmp/check/*.zip | grep -Ei '\.(apk|so|ttf|png|assets)$'
```

## 3. 文档

- [ ] `README.md` 的表格链接能打开（私有状态下用自己账号测）
- [ ] `docs/BYO-FILES.md` 的购买链接有效
- [ ] `docs/LEGAL.md` 的下架流程 / 联系方式可用
- [ ] 许可证：代码 MIT、文档 CC BY-NC 4.0、`ports/pal3` GPL-3.0 标注清楚

## 4. 转公开

```sh
# 审核完成后
gh repo edit gagadog/miyoo-flip-ports --visibility public --accept-visibility-change-consequences
gh repo edit gagadog/miyoo-ports-template --visibility public --accept-visibility-change-consequences
```

然后把 `README.md` 里“仓库目前是私有的”那段删掉，并确认 release 链接对外可访问。

## 5. 公开后

- [ ] 检查 GitHub Actions / Dependabot 没有报错（本仓库没有 CI）
- [ ] 关注 issue 里的 TAKEDOWN（见 `docs/LEGAL.md`）
- [ ] 如果厂商要求下架，先删对应 release 与源码目录，再更新 README
