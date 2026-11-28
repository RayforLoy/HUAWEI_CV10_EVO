# HUAWEI VR Glass CV10 连接指南

适用：支持 USB-C 视频输出（DP Alt Mode）的普通 Android 手机，Android 12 及以上。
内容包括安装最新版应用、连接头显、安装并打开 Wolvic、配对 CF20 手柄。

## 一、安装应用

把发布包里的三个最新版 APK 传到手机，逐个点击安装：

1. **runtime_broker-1.0.0-release.apk** — Khronos OpenXR Runtime Broker（必需）
2. **Monado-CV10-v0.1.4-rc.4-release.apk** — Monado CV10 运行时（必需，正式签名）
3. **Wolvic-1.11-aosp-release.apk** — Wolvic VR 浏览器（最新版本，正式签名）

如果手机上装过其他版本的 Wolvic 或运行时，先卸载再装，否则会因签名不同安装失败。

## 二、选择运行时

1. 打开手机上的 **Khronos OpenXR Runtime Broker**。
2. 在 Installed Runtimes（已安装运行时）中勾选 **Monado CV10**。

## 三、连接头显

1. 先打开一次 **Monado CV10** 应用，进入首页。
2. 用能同时传输画面和 USB 数据的数据线，把 CV10 接到手机。
3. 手机弹出「允许访问 USB 设备」时点 **允许**。
4. 戴上眼镜，佩戴传感器会点亮镜片背光。
5. 戴上后即可进入 VR 应用。

如果镜片没有画面：保持手机端不动，拔下眼镜端约 5 秒再接回，重新允许 USB 访问，然后重新打开 VR 应用。

## 四、安装并打开 Wolvic

1. 安装 **Wolvic-1.11-aosp-release.apk**（若已有旧版 Wolvic，先卸载）。
2. 在手机桌面打开 **Wolvic (Dev)**。首次启动时按屏幕提示完成初始化与权限允许。
3. 在 Wolvic 地址栏输入 WebXR 网页，例如 `https://immersiveweb.dev/`，打开页面。
4. 页面上出现 **Enter VR** / **VR** 按钮时点击，进入沉浸模式。
5. 进入后即可用 CF20 手柄的射线和按键操作网页。

注意：进入 VR 前请确认第二步已经在 Broker 里选中 **Monado CV10**，并且 Monado CV10 应用已经打开过一次。

## 五、配对 CF20 手柄

1. 在 **Monado CV10** 里进入 **更多选项 → CV10 蓝牙手柄**。
2. 唤醒手柄，点 **Scan for CF20**（扫描 CF20）。
3. 系统询问「附近设备」权限时点 **允许**，在结果里点选你的手柄。
4. 点 **配对并选用**。以后打开 VR 应用时手柄会自动连接。
5. 也可以手动输入手柄的蓝牙地址。

首次使用时，把手柄前端沿视线水平指向前方。使用中想调整正前方，面向目标、手柄前指，长按手柄 **Home** 键约 1 秒即可回正。

## 六、常见问题

| 问题 | 处理办法 |
|---|---|
| 镜片黑屏 | 戴上眼镜确认佩戴传感器；重插眼镜端 5 秒并重新允许 USB 访问 |
| Wolvic 里没有 VR 按钮 | 确认 Broker 已选 Monado CV10、Monado CV10 已打开过一次，换一个支持 WebXR 的网页 |
| 手柄没有反应 | 在「CV10 蓝牙手柄」里重新扫描并「配对并选用」；确认手柄已唤醒 |
| 射线方向偏了 | 手柄前端水平前指，长按 Home 约 1 秒回正 |
| 颜色偏白 | 使用本包内最新的 Wolvic 客户端 |
| 安装失败 | 先卸载手机上已有的 Wolvic 或旧版运行时，再装本包 |
