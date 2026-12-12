# Dungeon Squad 1.08.12 · 未完成移植

**状态：未完成。** 游戏能启动、进入加载页，但过场之后主界面黑屏。
本目录保留的是完整的排错脚本和结论，供后续继续。

详细记录见 [docs/ports/dungeon-squad.md](../../docs/ports/dungeon-squad.md)。

## 已确认

- 包名 `com.GameCoaster.DungeonSquad`，Unity 2021.3.45f1，IL2CPP，arm64。
- `libil2cpp.so` 约 80 MB，`libunity.so` 19 MB，`lib_burst_generated.so`。
- 资源在一个 Addressables bundle 里
  （`assets/aa/Android/defaultlocalgroup_assets_all_*.bundle`，约 24.5 MB）。
- 60 fps，RSS 810–820 MB，ALSA 正常出声。

## 已解决

1. **Addressables 路径**
   Android 上 `RuntimePath` 是 `jar:file://<apk>!/assets/aa`，在 host 里加载失败，
   贴图全空。把 catalog 的 InternalId 改成 `file:///.../assets/aa/Android/*.bundle`
   后 bundle 能加载。
2. **Google Play Billing**
   `PurchaseMgr.InitializePurchasing()` 在没有 BillingClient 时抛
   `NullReferenceException`，卡在 `ResourceMgr.OnRequestAtlas()` 的
   `WaitForCompletion`。把 RVA `0x2069670` 改成 `ret`（`c0 03 5f d6`）后不再报错。
3. **16:9**
   `UA_DISPLAY=fbdev` + `UA_ASPECT=16:9` 可以按 640×360 渲染再放大，避免裁切。

## 仍未解决

过场结束后主界面黑屏。GL trace 显示：

```text
fb1 640x360 clear=CDS draws 15 verts ~6900
fb0 640x360 clear=-   draws 1  verts 3
```

游戏在 fb1 画了 15 个 draw，然后只往 fb0 blit 了一个全屏三角。日志里
`Spriteatlas Requested`、`OutGameAdmin.Awake/Start` 都正常，没有异常。
怀疑是 URP/RT blit 或 `Graphics.Blit` 路径在 `ua_host64` 下的兼容问题，
脚本里保留了 `patch_rt*.py`、`patch_keep*.py`、`patch_fb*.py` 等尝试。

## 脚本

```text
scripts/
├─ patch_il2cpp.py / patch_iap_only.py   # 改 RVA
├─ patch_catalog.py / fileurl_nocrc.py   # Addressables 路径
├─ patch_rt*.py / patch_keep*.py         # RT/blit 试验
├─ dump_gltrace.sh / inspect_gltrace.sh  # GL 跟踪
├─ disasm_method.py / find_callers.py    # 反汇编辅助
└─ rd*/swapsync*/paths*                  # LD_PRELOAD 探针
```

## 自备文件

正版 **Dungeon Squad 1.08.12** APK + `ua_host64`。仓库不含任何游戏文件。

## 许可

脚本 MIT；游戏与商标归 GameCoaster。
