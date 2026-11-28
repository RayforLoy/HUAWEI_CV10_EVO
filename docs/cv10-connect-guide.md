# HUAWEI VR Glass CV10 + CF20 连接指南

适用环境：XREAL Beam Pro（X4000，Android 14）+ Monado CV10 运行时 `0.1.4-rc.4` + Khronos OpenXR Runtime Broker。
其他支持 USB-C DP Alt Mode、能枚举 CV10 USB HID 的 Android 手机同样适用。

## 0. 需要的东西

| 项目 | 要求 |
|---|---|
| 头显 | HUAWEI VR Glass CV10，EDID `HUAWEIAV03`，3200×1600 |
| 线缆 | 能同时传 DP 视频并枚举 USB HID（`12d1:107e`）的数据线；仅供电/视频的线不行 |
| 手柄 | HUAWEI CF20 蓝牙 3DoF 手柄（可选） |
| 手机 | Android 12+ 推荐（Presentation 通路）；Android 10/11 需授予「显示在其他应用上层」 |
| APK | 运行时、Runtime Broker、可选 Wolvic 客户端，见本地发布包 `README.md` |

## 1. 安装

```powershell
adb connect <手机IP>:5555
adb -s <手机IP>:5555 uninstall org.cv10.monado.out_of_process
adb -s <手机IP>:5555 install -t Monado-CV10-v0.1.4-rc.4-lc700x-arm64.apk
adb -s <手机IP>:5555 install -t runtime_broker-dev-debug.apk
adb -s <手机IP>:5555 install -t Wolvic-1.11-aosp-arm64-debug.apk
```

与官方发布版签名不同，覆盖安装前先卸载。Broker 和运行时必须使用发布包里的同一组。

## 2. 连接头显

1. 手机上打开 **Monado CV10**，进入 AboutActivity 前台。Android 14 禁止后台启动前台服务，不先打开一次会导致客户端连不上运行时。
2. 打开 **Khronos OpenXR Runtime Broker**，在 Installed Runtimes 里勾选 **Monado CV10**。
3. 接上 CV10，按系统提示允许 USB 访问。外屏应以 3200×1600@70（Beam Pro）或 90 Hz（Fold7）枚举。
4. 戴上眼镜：佩戴传感器点亮镜片背光；也可由运行时发送 `AT^SWITCHSCREEN=1` 唤醒。

原厂线若使用线盒，先接 5 V / 2 A 辅助供电，再接已解锁的手机。若系统截图有双目画面而镜片仍黑，保持手机端和供电不动，只拔下眼镜端约 5 秒再接回，重新允许 USB 访问。

诊断命令：

```powershell
adb -s <手机IP>:5555 shell dumpsys display | Select-String 'HDMI Screen'
adb -s <手机IP>:5555 shell dumpsys SurfaceFlinger --display-id
adb -s <手机IP>:5555 logcat -d | Select-String 'CV10 target|path=|SWITCHSCREEN|estimated_frame|IMU samples'
```

预期日志：

```
I MonadoView: CV10 target id=... name=HDMI Screen active={3200x1600, fps=70.0} path=presentation
I monado.u_pc_fake_create: estimated_frame_period: 14.285714ms
I MonadoCV10: CV10 PCUI AT^SWITCHSCREEN=1 OK
I hello_xr: XR_SESSION_STATE_VISIBLE->XR_SESSION_STATE_FOCUSED
```

## 3. 连接 CF20 手柄

1. 打开 Monado CV10 的 **更多选项 → CV10 蓝牙手柄**。
2. 唤醒手柄，点 **Scan for CF20**，在 Android 权限提示中允许「附近设备」，点选扫描结果；也可直接填写蓝牙地址。
3. 点 **配对并选用**。Monado 保存地址后，新的 OpenXR 会话会自动连接；**Android 系统配对**可另外建立系统蓝牙绑定。
4. CF20 连上后自动接管指针。返回键关闭 3D 菜单，短按 Home 回菜单首页，长按约 1 秒使菜单/指针回正。
5. 手机虚拟手柄与 CF20 可分别占用左右手：默认 CF20 为右手、手机为左手；启动器里可交换或设为仅手机。

首次连接时把手柄前端沿视线水平指向前方。游戏中要调整正前方时，面向目标、手柄前指，长按 Home 约 1 秒；运行时会重设 `LOCAL` / `LOCAL_FLOOR` 的水平朝向。

## 4. 启动 OpenXR 应用

从桌面或启动器启动 hello_xr / Wolvic。会话进入 FOCUSED 后：

- hello_xr 显示左右眼画面；Wolvic 可打开 WebXR 页面（如 `https://wonderlandengine.com/zh/showcase/`）
- 手柄射线与手柄模型朝向一致；按键、触控板可操作

如果手柄没有输入，确认会话确实是 FOCUSED，且 CF20 已在「CV10 蓝牙手柄」页显示为已选用。

## 5. 常见问题

| 现象 | 处理 |
|---|---|
| 应用连不上运行时 | 先打开 Monado CV10 的 AboutActivity，再启动客户端；Android 14 会拒绝后台起服务 |
| 镜片黑、手机屏正常 | 检查佩戴传感器；重新插拔眼镜端 5 秒并重新允许 USB 访问；确认 `path=presentation` |
| 外屏被当成手机镜像、内容缩成中间一条 | 重插使外屏以 3200×1600 重新枚举，再启动应用 |
| 手柄连上但按键无反应 | 在「CV10 蓝牙手柄」里重新扫描并「配对并选用」；断开后等待重连或轻触手机提示 |
| WebXR 进页面崩溃 | 确认运行时/Wolvic 均为本包版本；Wolvic AOSP 版需保留 `WAKE_LOCK` |
| 颜色偏白 | 使用发布包内的 AOSP Wolvic，已修 sRGB swapchain 颜色校准 |

## 6. 参考

- 手柄连接与校准：`controller/README.md`
- CF20 蓝牙协议：`controller/cf20-protocol.md`
- 原厂手机与 CF20 切换：`controller/oem-controller-switching.md`
- 运行时手柄/定位套件说明：`ports/Monado_CV10/README.md`
- 通用 Android 兼容与黑屏排查：`docs/cv10-beampro-compat.md`
- 颜色与 WebXR 校准：`docs/cv10-color-calibration.md`
- 发布包说明：`.research/release-monado-cv10-beampro/README.md`
