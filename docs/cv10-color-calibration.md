# CV10 / Wolvic 适配记录

## 颜色

镜片画面偏白来自 Wolvic 上游的颜色路径，不是 Monado 运行时或 CV10 光学链路。

`DeviceDelegateOpenXR` 原先只给 Oculus/PFDM 平台选择 sRGB swapchain，AOSP 等通用 OpenXR
分支使用 `GL_RGBA8`。CV10 合成器把 RGBA8 当线性数据再编码一次，导致 WebXR 内容二次编码。
修复后 AOSP 优先选 `GL_SRGB8_ALPHA8`，不支持时回退 `GL_RGBA8`，并关闭
`GL_FRAMEBUFFER_SRGB_EXT`。仅关闭 framebuffer SRGB 而不改 swapchain 格式无效。

## 双手柄

Wolvic AOSP 分支现在同时支持手机手柄和 CF20：

- 运行时系统名包含 `CV10` 时启用 `/interaction_profiles/huawei/controller`，不再按手机型号过滤。
- 华为 profile 只绑定实际存在的组件：trigger `value`、trackpad `click/touch` 与二维
  `trackpad`、Back `click`。多余的 `trigger/touch`、`back/touch/value` 和
  `trackpad/value` 会使整组 suggested bindings 被运行时拒绝。
- AOSP 包加入 HVR 模型资源；左手使用由 Monado phone GLB 转换的
  `vr_controller_cv10_phone.obj`，右手使用 `vr_controller_focus.obj`。
- 第一个手柄就绪时预加载同 profile 的左右手模型，避免较晚连接的 CF20 没有模型。
- Monado 新增 `connectPhonePad` IPC，标准 OpenXR Loader 客户端无需建立旧式 Monado
  socket 也能连接手机手柄服务。Wolvic 按 Activity 的 resume/pause 激活或隐藏悬浮层。

## 实机验证

XREAL Beam Pro / Android 14 / CV10：

```text
OpenXR: NEW active mapping /interaction_profiles/huawei/controller
Loading file: 'vr_controller_focus.obj'
Loading file: 'vr_controller_cv10_phone.obj'
Cv10PhonePad: Phone controller overlay active
```

左右手均获得射线，手机触摸板与 CF20 的 trigger/trackpad/back 输入绑定到华为原生输入。
会话保持 `XR_SESSION_STATE_FOCUSED`，外屏为 `3200×1600@70`，`path=presentation`。

## 源码与发布

- Monado：`ports/Monado_CV10`，`v0.1.4-rc.6` + `226a2ae`
- Wolvic：`ports/Wolvic_CV10`，`cv10/upstream-main`，`e3d2f92e1`
- 正式 Wolvic 1.11 APK SHA-256：
  `1503C7BC9D5C08439633AFC690C881F91513237B7ABD200496FA8FD230F9D617`
- 三个发布 APK 使用同一 `CN=CV10 Local Release` 证书，均无 `testOnly`/`debuggable`。

## 相关

- [通用 Android 兼容与黑屏排查](cv10-beampro-compat.md)
- [手机连接指南](cv10-connect-guide.md)
