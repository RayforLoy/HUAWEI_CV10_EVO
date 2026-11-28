# CV10 / Wolvic 颜色校准记录

## 结论

镜片画面偏白是 **Wolvic 上游的颜色路径问题**，不是 Monado 运行时、CV10 光学或 Beam Pro 硬件的问题。
上游 `DeviceDelegateOpenXR` 只给 Oculus/PFDM 平台选 sRGB swapchain；AOSP / Lynx 等通用 OpenXR 分支
一律用 `GL_RGBA8`，而 CV10 这类合成器把 RGBA8 当线性数据再编码一次，导致已经 sRGB 编码的 WebXR
内容被二次编码，画面发白。

## 现象对照

| 客户端 | 颜色 |
|---|---|
| 官方 Wolvic lynx v1.10（Gecko） | 偏白 |
| 官方 Wolvic lynx v1.4（Chromium） | 偏白 |
| 上游 main 编译的 AOSP arm64 / Gecko（1.11） | 偏白 |
| qiyu 定制构建 1.11.38 | 正常 |

hello_xr 的颜色始终正常，说明运行时与畸变链路没有问题。

## 根因（源码位置）

`app/src/openxr/cpp/DeviceDelegateOpenXR.cpp`

- `State::GetSwapChainCreateInfo()`：
  - 上游：`#if OCULUSVR || PFDMXR` → `GL_SRGB8_ALPHA8`，否则 `GL_RGBA8`
  - CV10 风格运行地对 `GL_RGBA8` swapchain 按线性处理并再做一次 sRGB 编码
  - qiyu 颜色诊断记录：PM5544 测试图 `189 → 224`、`130 → 190`
- `State::StartFrame()`：`glDisable(GL_FRAMEBUFFER_SRGB_EXT)` 原本只对
  `OCULUSVR || PICOXR || PFDMXR` 生效

仅加 `glDisable(GL_FRAMEBUFFER_SRGB_EXT)`（把 AOSP 加进那个宏）**无效**，已于
`ports/Wolvic_CV10` 的 `d06f3c02f` 撤回。必须同时改 swapchain 格式。

## 已应用的修复

仓库：`ports/Wolvic_CV10`，分支 `cv10/upstream-main`（基于 igalia 上游 `main` `5e1069df8`）

- `13a7310d9 fix(aosp): select sRGB swapchain to match CV10 color handling`
  - AOSP 分支优先选 `GL_SRGB8_ALPHA8`，运行时不支持时回退 `GL_RGBA8`
  - AOSP 分支也关闭 `GL_FRAMEBUFFER_SRGB_EXT`

qiyu fork 侧的对应改动位于其工作树未提交的 color-diagnostics 改动中（补丁副本
`.research/tmp-qiyu-color-stash.patch`），其中还有 `QIYUCOLOR` 诊断输出。

## 状态

- 最终 AOSP 包已实机复核：`Wolvic-aosp-arm64-gecko-generic-debug.apk`
  （SHA-256 `80EF619FF587AFA0CC95D9E249C70DA20FB3631F31E456DC25D782C3E908CF6F`），
  WebXR 不闪退、颜色正常、CF20 手柄射线与模型朝向一致。这是推荐的通用客户端，已放入本地发布包
- 除颜色外，同一分支还修了三个 WebXR/手柄问题：AOSP manifest 保留 `WAKE_LOCK`（否则 Gecko 的
  `NotifyWakeLockChanged` JNI 空指针崩溃）、`ExternalVR.cpp` 把未知控制器类型映射到
  `OculusTouch3` 且 `xrCreateHandTrackerEXT` 失败时不中断输入源、无有效 aim pose 时改用 grip pose
  同时驱动 WebXR 目标射线与手柄模型（与 1.11.38 的 qiyu 构建一致）
- `Wolvic-1.11.38-arm64-debug.apk`（qiyu 构建）颜色也正常、WebXR 与手柄也正常，但含 qiyu 定制逻辑，
  仅作为回退选项
- 这些问题都是上游行为，适合向上游 Wolvic 提 issue/PR；本仓库的版本是本地修复

## 相关

- [通用 Android 兼容与黑屏排查](cv10-beampro-compat.md)
