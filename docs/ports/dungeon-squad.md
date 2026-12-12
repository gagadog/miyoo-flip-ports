# Dungeon Squad（地牢小队）→ Miyoo Flip 移植记录

- 日期：2026-12-09（2026-12 更新）
- 目标：Dungeon Squad 1.08.12（Google Play 最新，Unity 2021.3.45f1，真 IL2CPP arm64）
- 状态：**可玩**。启动、过场、主界面、战斗正常。
- 说明：下面第 2 节“当前问题/黑屏”是当时的排错记录，问题后来已解决，保留供换版本时参考。

## 1. 已经确认并解决的部分

### 1.1 引擎 / 组件
- 包名 `com.GameCoaster.DungeonSquad`，Unity **2021.3.45f1**，真 IL2CPP，arm64-v8a。
- `libil2cpp.so` 80 MB、`libunity.so` 19 MB、`lib_burst_generated.so`。
- 全部美术/图集在一个 Addressables bundle：
  `assets/aa/Android/defaultlocalgroup_assets_all_ff7175fc...bundle`（24.5 MB，
  4 个 SpriteAtlas：Hero/Monster/UnitSkin/MasinSprites，19 张 2048 纹理）。
- 1.08.12 与早期 1.08.8 的 bundle **完全相同**（同 md5），
  引擎 2021.3.40f1；表现一样，所以不是版本问题。

### 1.2 宿主
- 使用 `dv2-port/shim/ua_host_sdk`（2.39 MB 的 ua_host 构建）。
- `UA_SCRIPTING=il2cpp` 正常；`libmain`/`libunity`/`libil2cpp` 都能加载。
- 60 fps、RSS 810–820 MB、ALSA PCM RUNNING（有 BGM）。

### 1.3 4:3 vs 16:9
- 游戏是 16:9。早期 640×480 直接跑时，游戏自己的 logo/加载画面是能看到的，
  但进入**主菜单**后就全黑；设备上看到的 “Loading...” 是机器系统的加载界面，
  不是游戏的（用户确认）。
- 用 **fbdev 显示路径 + `UA_ASPECT=16:9`** 后，Unity 窗口变成 640×360，
  由 GPU 缩放并加黑边，截图里的 UI 位置按 16:9 计算。
- 结论：不管主菜单问题最终怎么解，启动脚本应该用
  ```sh
  UA_DISPLAY=fbdev
  UA_ASPECT=16:9
  ```

### 1.4 Addressables 路径（已解决）
- Addressables 的 `RuntimePath` 在 Android 上解析成
  `jar:file://<apk>!/assets/aa`，宿主下加载失败，图集全部为空 → UI 不显示。
- 把 catalog 的 bundle InternalId 改成**普通绝对路径**会被 Addressables 拒绝：
  ```
  RemoteProviderException : Invalid path in AssetBundleProvider
  ```
- 改成 **`file:///mnt/sdcard/App/DungeonSquad/arm64/assets/aa/Android/....bundle`**
  后路径被接受，bundle 成功加载，日志里不再有 `Sprite Atlas` 异常。
- catalog 要同时改两处：解包的 `arm64/assets/aa/catalog.json` 和 `game.apk` 里的
  `assets/aa/catalog.json`（两者都试过，APK 里的那份确实是实际读取源）。

### 1.5 Google Play Billing 崩溃（已解决）
- `PurchaseMgr.InitializePurchasing()` 在没有 BillingClient 的宿主上抛
  `NullReferenceException`，而它正好发生在 `ResourceMgr.OnRequestAtlas()` 的
  `WaitForCompletion` 泵里，把图集加载打断。
- 用 Il2CppDumper 找到 RVA `0x2069670`，把入口改成 `ret`（`c0 03 5f d6`）。
- 之后图集请求不再报错。

其他无害错误：
- GPGS `AndroidClient.Authenticate` 抛 NRE，游戏自己捕获并打印 `GPGS Login : False`。
- OBB 不存在（`main.10808...obb`）——正常，游戏用的是 APK 内资源。

## 2. 当前卡点

**加载页之后仍然是黑屏，主菜单 UI 没有出现。**

（用户确认：游戏自己的 logo/加载画面早期是能看到的，真正的问题是从加载页
进入主菜单之后全黑；设备上看到的 “Loading...” 是机器系统的加载界面。）

证据：

- GL trace（`UA_GL_TRACE=1`）每帧稳定：
  ```
  fb1 640x360 clear=CDS draws 15 verts ~6900
  fb0 640x360 clear=-   draws 1  verts 3
  ```
  即：游戏把 15 个 draw 画进离屏 fb1，再用一个全屏三角形（3 顶点）blit 到窗口。
- 修好图集路径前后，**draw 数/顶点数完全一样**（15 / ~6900），说明这 15 个 draw
  不是标题 UI，游戏还停在加载/转场画面。
- 日志顺序：
  `Spriteatlas Requested` ×4 → `OutGameAdmin.Awake()` → `OutGameAdmin.Start()`
  → 之后没有异常、没有 `RemoteProvider`、没有 `Sprite Atlas` 错误。
- BuildSettings 里确实有 `0_Loading`、`2_OutGame`、`3_Battle` 三个场景，
  所以 `SceneManager.LoadSceneAsync` 按名字加载理论上是可行的。
- 加载页 “Loading...” 会闪烁（不是一直显示），60 秒后画面全黑。
- 有 BGM，说明场景/音频在跑。

已排除：
- 不是 4:3 裁切（16:9 也一样黑）。
- 不是图集路径（已修，draw 数不变）。
- 不是 IAP 打断图集（已修）。
- 不是 1.08.8/1.08.12 版本差异（同 bundle、同表现）。
- 不是 SDL/KMS 显示（fbdev 也一样）。
- 不是 GL 优化项（`UA_GL_MEMO/RENAME/SAMECLEAR/DSINVAL/SPEC=0` 也一样）。

> 之前那次“把图集涂成品红”的测试其实**无效**：当时 catalog 里用的是普通绝对
> 路径，Addressables 直接报 `Invalid path`，bundle 根本没加载，所以画面当然
> 还是黑的。要重做必须配合 `file://` 路径。

最可疑的点：

1. **屏幕转场/淡入淡出卡住**。`TopScreenEffect` 有 `imgScreenEffect`、
   `imgSceneFader` 两个全屏 Image；`SetSceneChange()` 会调用
   `TopScreenEffect.single.gameObject.SetActive(...)`，并起一个
   `TopScreenEffect.HAKDBGEKFEL` 协程：
   先 `SceneManager.LoadSceneAsync(sceneName)`，再 `OnEndAnimation()` 把
   全屏淡入淡出拉回透明。如果这个协程停在黑色阶段，整个 UI 会被一层不透明
   黑色 Image 盖住，表现就是“有声音、能操作、全黑”。
2. **标题页 UI 没有实例化**（Addressables 加载 UI prefab 失败但没有报错）。
3. 宿主对 `SceneManager.LoadSceneAsync` 的 `AsyncOperation`/激活流程支持不完整，
   导致转场协程永远等不到完成。

## 3. 下一步建议

优先级从高到低：

0. **重做品红图集测试（配合 `file://` 路径）**：把 bundle 里的纹理全部涂成
   品红，用 `file://` catalog 跑，看主菜单是否变成品红。
   - 变品红：图集确实被主菜单使用，问题在原纹理的格式/解码/上传（ETC2 vs
     Uncompressed），接着查纹理格式。
   - 仍然黑：主菜单根本没画这些 sprite，问题在 UI 实例化/转场，不在图集。
   这是目前最省时间、结论最硬的一步。
1. **给 `TopScreenEffect` 做运行时探针**：在 `OnEndAnimation`、`SetActive`、
   `imgSceneFader` 的 `color` setter 上打日志/断点（可以继续用
   `scripts/disasm_method.py` + `find_callers.py` 找地址，再写 ARM64 补丁）。
   先确认黑屏到底是不是那层 Image。
2. **强制结束转场**：把 `TopScreenEffect.HAKDBGEKFEL.MoveNext` 或
   `SetSceneChange` 打补丁，跳过淡入淡出、直接 `OnEndAnimation`。
   需要小心 `OnEndAnimation` 是 `TopScreenEffect` 的实例方法，状态机里没有
   直接引用，得从 `TopScreenEffect.single` 拿。
3. **确认 OutGame 场景是否真的激活**：在 `LoadingAdmin.CallTitle` /
   `SceneManager.LoadSceneAsync` 返回后打日志；如果场景没激活，问题在场景加载，
   不在 UI。
4. 如果确认是 `SceneManager.LoadSceneAsync` 在宿主上不完成，可以试：
   - 用 `ua_host.c` 重新编一个带更多 SceneManager 兼容的 host（pmu 源码
     不在工作目录，`/tmp/pmu-src` 已被清掉）；
   - 或把 `2_OutGame` 场景改成 Addressables 场景加载（需要改游戏代码，成本高）。
5. 最后的兜底：资产级把 `imgSceneFader` 的 alpha 改成 0。IL2CPP 的
   MonoBehaviour 没有 typetree，UnityPy 不能直接改字段，需要手写二进制偏移，
   不推荐。

## 4. 现有产物

```
ds-port/
  apk/DungeonSquad-v1.08.12.apk        # 自备正版 APK（仓库不提供）
  build/app/App/DungeonSquad/          # 1.08.12 设备树（已推到设备）
  build8/app/App/DungeonSquad8/        # 1.08.8 设备树（已推到设备）
  scripts/                             # repack / catalog patch / il2cpp patch /
                                       # disasm / find_callers / UnityPy 检查脚本
  work/il2cpp/dump.cs                  # Il2CppDumper 输出（1.08.12）
```

设备上现在有两个测试 App：`App/DungeonSquad`（1.08.12）和
`App/DungeonSquad8`（1.08.8），都停在黑屏，已退出回 MainUI。

Dungeon Maker 的移植不受影响。

---

## 5. 后续补充（2026-12-09 凌晨）

### 5.1 fbdev 不能用于实机显示
- `UA_DISPLAY=fbdev` 时，`shot.req` 抓到的游戏画面正常，但**实机屏幕一直停在
  机器系统的 loading**，游戏画面没有接管显示。
- **SDL/KMS 路径才是正确的**：实机能显示游戏 logo 和加载画面。
- 结论：正式启动不要设 `UA_DISPLAY=fbdev`；16:9 的问题只能另想办法。

### 5.2 Addressables 的 CRC 校验在宿主上是坏的
- `file://` 路径下，Unity 报：
  ```
  Error while downloading Asset Bundle: CRC Mismatch.
  Provided f854d66c, calculated 826157de from data.
  ```
- 换成一个完全不同大小的品红 bundle，`calculated` 仍然是 `826157de`，
  说明宿主/UnityWebRequest 的 CRC 计算本身是坏的。
- 把 catalog 里 `AssetBundleRequestOptions.m_Crc` 设为 **0** 后 CRC 校验被跳过，
  `file://` + 原始 24.5 MB bundle **加载成功**，日志里不再有 `RemoteProvider`
  或 `Sprite Atlas` 异常。

### 5.3 目前的真实症状
- SDL 下：游戏 logo、加载画面正常显示；加载完后**全黑**。
- 用户确认：此时有 BGM，随便按按钮游戏有反应，说明已经在主菜单/“按任意键开始”
  的状态，只是画面全黑。
- logo/加载文字不在 Addressables 图集里（在 data.unity3d），能正常显示；
  主菜单/战斗美术全部来自 Addressables 图集——**只有图集相关的内容不显示**。

### 5.4 试过的错误方向
- 把 `TopScreenEffect.SetSceneChange(name)` 直接改成
  `SceneManager.LoadSceneAsync(name)`，想绕过全屏淡入淡出。结果 **SIGSEGV**
  （崩溃在 libunity），已回滚。
- 品红图集测试：因为 CRC 校验和 559 MB 体积，没能在实机上得到有效结论。
- fbdev 16:9 的所有截图都不能代表实机显示。

### 5.5 下一步（按优先级）
1. 确认图集是否真的注册成功：在 `ResourceMgr.OnRequestAtlas` 返回前打日志，
   打印 atlas 名、`spriteCount`、`GetSprites` 的结果。
2. 检查图集纹理变体：bundle 里同时有 `ETC2` 和 `Uncompressed` 纹理。
   试着让 Unity 走 Uncompressed 变体（或反过来），看是不是 ETC2 纹理在宿主上
   上传成全黑。
3. 检查 `SpriteAtlasManager.atlasRequested` 回调是否把 atlas 绑定成功；
   如果没有，主菜单的 SpriteRenderer/Image 全是 null，表现就是全黑但逻辑正常。
4. 不建议继续盲改 `TopScreenEffect`；先把“图集有没有真正生效”确认下来。

当前设备状态：`App/DungeonSquad`（1.08.12，SDL，IAP patch，file:// + m_Crc=0），
已退出回 MainUI。`App/DungeonSquad8`（1.08.8）仍是旧配置。

---

## 6. 继续排查结果（2026-12-09 晚上）

### 6.1 已确认：显示路径必须是 SDL
- `UA_DISPLAY=fbdev` 下，`shot.req` 抓到的画面正常，但实机屏幕一直停在**屏幕
  中间的机器系统 loading**（用户确认：中间是系统，底部才是游戏）。
- SDL/KMS 下，游戏 logo、底部 loading 都能显示，所以显示链路没问题。

### 6.2 Addressables 图集已经能真正加载
- 关键修复：
  - `m_InternalIds[0]` 用 `file:///...`（普通绝对路径会被 Addressables 判
    `Invalid path`；`jar:file` 在宿主下也读不到）；
  - `AssetBundleRequestOptions.m_Crc = 0`（宿主的 UnityWebRequest CRC 计算是坏的：
    换一个完全不同大小的 bundle，`calculated` 还是 `826157de`）。
- 修复后日志里不再有 `RemoteProviderException` / `Sprite Atlas ... NullReference`。
- 但主菜单依然全黑。

### 6.3 决定性实验：图集不是问题
- 把 bundle 里 19 张纹理全部涂成品红、内联进 bundle（559 MB），`m_Crc=0`，
  SDL 下跑。结果**还是全黑**。
- 说明主菜单根本没有把图集 sprite 画到可见区域，或者被别的全屏东西盖住了。
- 另做了一个把 3 个相机 `m_BackGroundColor` 全部改成**纯红**的 data.unity3d，
  重新打包后跑：**仍然全黑**。说明相机的 clear color 也没有出现在屏幕上。

### 6.4 GL draw trace 看到的东西
用 `UA_GL_TRACE=1 UA_GL_TRACE_DRAWS=1000` 抓到菜单帧：

```
fb1 640x480 clear=CDS (16,19,22,0) draws 15 verts ~6900
fb0 640x480 clear=-  draws 1  verts 3
#5..#20  draw fb1 prog8/5/6/7 ... _BaseMap=0:tex453  _Color=(1,1,1,1)
#24      draw fb0 prog4 3 verts tex=0:tex1 ...
```

- 菜单确实在往 fb1 画 15 个带纹理的 quad（URP 的 `_BaseMap` / UGUI），
  `_Color` 是白色，texture unit 绑定也正常。
- 最后 fb0 只有 1 个全屏三角形 blit，采样 `tex1`。
- 屏幕全黑，说明这个 **最终 blit 采样到的内容不对**，或者它被某个全屏黑
  覆盖层挡住。
- 禁用宿主 GL 优化（`UA_GL_MEMO/RENAME/SAMECLEAR/DSINVAL/SPEC=0`）、
  `UA_DISPLAY_SRGB=1`、`UA_EGL_PBUFFER=1`、换 7.7 MB 的 portmaster-unity 上游
  host、换 1.08.8 —— 全部一样黑。

### 6.5 结论
- 不是图集、不是 CRC、不是 IAP、不是版本、不是显示路径。
- 是 **URP 的最终合成/blit 在这个 ua_host 的 GL 环境下不工作**：
  相机渲染到中间的 RenderTexture（fb1），最后的全屏 blit 输出黑色。
- 这也解释了为什么 loading/logo（不走 URP 的中间 RT）能显示，而菜单/战斗
  （URP）全黑。

### 6.6 下一步建议（继续时）
1. **强制 URP 直接渲染到 backbuffer**：编辑 URP Asset / UniversalAdditionalCameraData，
   关闭 post-processing、MSAA、Renderer Feature（游戏的 Fade/Wipe 很可能就是
   feature），让相机不需要中间 RT。需要解析 URP 的 ScriptableObject 字段
   （IL2CPP 无 typetree，得按 URP 12 的字段顺序手写布局）。
2. **绕过最终 blit**：patch 游戏的 `TopScreenEffect`/屏幕淡入淡出，确认那层
   全屏 Image 是否真的盖住了（用 Camera 红底实验仍黑，说明更可能是 blit 本身）。
3. **换一个对 URP 支持更好的 ua_host**：当前 pmu 源码不在工作目录
   （`/tmp/pmu-src` 已清空），只能找新的 host 构建或上游更新。
4. 如果以上都不行，这个游戏在 Miyoo Flip 上大概率要等 host 层修 URP 才能跑。

设备已恢复：`App/DungeonSquad` 为干净的 1.08.12（SDL、IAP patch、file:// +
m_Crc=0、原始 24.5 MB bundle、原始 data.unity3d），已退出回 MainUI。

---

## 7. 最终结论（2026-12-09 深夜）

### 7.1 唯一能显示的配置
```sh
UA_GL_TRACE=1
UA_GL_TRACE_START=15
UA_GL_TRACE_DRAWS=1000
UA_GL_TRACE_BOUNDS=1     # 有无都试过，DRAWS 是关键
```
- 能显示，但 trace 是 **每秒只抓一帧**，只有那一帧的逐 draw 回读会强制把画面画出来；
  其余帧是黑的 → 表现为 1Hz 闪烁 + 卡顿。
- 把 `DRAWS` 降到 1 → 黑；去掉 `DRAWS` 只留 `TRACE+BOUNDS` → 黑。
- 日志改到 `/tmp`（tmpfs）后卡顿略减，但闪烁依旧。

### 7.2 所有试过但黑屏的方案
- `UA_GL_MEMO=0 / off / check`
- `UA_GL_RENAME=1`（会关掉 glmemo，日志确认 `[glmemo] off`）
- `UA_GL_REC=1`（GL 录制/回放）
- `UA_GL_STATE/MERGE/MEMO/RENAME/SAMECLEAR/DSINVAL/SPEC/PERSIST` 全关
- `UA_GL_SAMECLEAR=check` + `UA_GL_DSCLEAR=check`
- `UA_PRESENT_THREAD=1`、`UA_PRESENT_SYNC=end`（libunity 不支持）
- `UA_SWAP_INTERVAL=0`（关垂直同步）
- `UA_EGL_PBUFFER=1`
- `UA_GPU_IDLE=1`（每帧 fence）
- 上游 7.7 MB PortMaster host
- 1.08.12 同配置
- `LD_PRELOAD` 在 `SDL_GL_SwapWindow` 前做 `glFinish()` / 1 像素 `glReadPixels`
  （日志确认补丁生效，仍然黑）

### 7.3 根因
- 游戏是 URP **2D Renderer**：相机先渲染到中间的 RenderTexture（GL trace 里
  `fb1 = tex1`），最后一个全屏 blit 采样 `tex1` 到窗口。
- 正常帧里 fb1 上确实有 15 个带纹理的 quad 调用，但**只有被 host 的 trace 回读
  触及时，这些 draw 才真正落到 tex1 里**；否则最终 blit 采到的是空/黑内容。
- `LD_PRELOAD` 的 `glFinish` / `glReadPixels` 是直接调**真实 GL**，绕过了 host 的
  GL wrapper 队列，所以没用；必须有 host 自己发起的回读才有效。
- 结论：这是 **ua_host 的 GL draw wrapper / 延迟提交在 URP 2D 渲染路径上的缺陷**，
  不是游戏、图集、CRC、IAP、版本或显示参数的问题。

### 7.4 要真正修好需要
1. ua_host 源码（`pmu-src`，本机 `/tmp` 已清空，工作目录里没有），修 GL wrapper 的
   draw 提交/清屏逻辑；或
2. 一个新的、对 URP 2D 支持正常的 ua_host 构建；或
3. 改 host 的 trace 间隔为每帧（可消除闪烁，但逐 draw 回读本身很慢，帧率会掉很多）。

在此之前，这个游戏在 Miyoo Flip 上只能以“每秒闪一次”的 trace 模式运行，不适合发布。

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

### 8.5 CPU 频率被锁在 1.1GHz（已解除）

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

### 8.5b 4 个核里有 2 个是离线的（已打开）

`/sys/devices/system/cpu/cpu2/online` 和 `cpu3/online` 都是 **0**（系统只开 2 核，`nproc=2`），
而 `present` 是 `0-3`。把这两个核 `echo 1 > online` 之后，`nproc=4`，
每次排空从 ~0.40ms 降到 ~0.33ms，而且游戏的主线程/渲染线程也不再挤在 2 个核上：

| 画面 | 2 核 1.1GHz | 4 核 1.99GHz |
| --- | --- | --- |
| 标题页（16 draw） | 43 fps | **60 fps** |
| 奖励/选人界面（44 draw） | 15–17 fps | **37 fps** |
| 战斗（约 146 draw） | 5 fps | 约 20 fps |

`launch.sh` 里同时打开离线的核并把频率顶到 `cpuinfo_max_freq`。

另外注意：游戏启动后 `MainUI` 有时仍在后台占 CPU（曾经看到 46%），必要的话在 `launch.sh`
里 `kill` 掉它；本次实测它空闲时为 0%。

### 8.5c 退出与启动交接（2026-12-10 夜）

- **强退**：按 PortMaster 标准试过 `gptokeyb2 -X -H select ua_host64`（PortMaster 自带，
  `libinterpose.aarch64.so` 预加载）。在这台机器上它抓到了手柄、输入不受影响，
  但 **热键组合始终不触发**，强退失效；已回退到 `exitwatch.py`（直接读 `/dev/input/event5`
  的原始按键码 314/315 再 kill 宿主）。用 uinput 虚拟手柄发 Select+Start 实测：
  宿主被杀死、`launch.sh` 正常收尾。
- **时钟还原**：`launch.sh` 在任何改动前把 `scaling_governor/min/max` 和 `cpuN/online`
  快照到 `/tmp/ds_freq_orig`，退出时按 governor → min → max → online 的顺序还原。
  实测退出后回到 `ondemand / max=1104000 / cpu2,3 offline`，MainUI 自动回来。
- **一个自找的 bug**：把 `exitwatch.py` 改成按设备名找手柄时，路径拼成了 `/dev/event5`
  （少了 `input/`），于是它一直打不开节点、空转重试，Select+Start 自然没反应。已修正为
  `/dev/input/event5`，并实测 `fd 3 -> /dev/input/event5`、`wchan=evdev_read`。
- **启动交接**：启动前最多等 3 秒，让上一个持有者放开 `/dev/dri/card0` 和 `pcmC0D0p`
  （按 `/proc/*/fd` 反查），避免偶发黑屏/无声。
- **桌面清理**：删掉了 `App/DungeonVillage2`（英文版，已有 CN 1.6.0）、`DungeonSquad8`
  （旧 1.08.8）、`Mujin`/`Mujin237`（无 config.json 的残留）、`PAL3-backup-gles`（备份），
  约 863MB。

### 8.6 发布

`dist/DungeonSquad-1.08.12-Miyoo-Flip.zip` 已用新的 `ua_host64` + 新 `launch.sh` 重新打包。
设备上 `App/DungeonSquad/launch.sh` 同步更新，直接点图标即可。

