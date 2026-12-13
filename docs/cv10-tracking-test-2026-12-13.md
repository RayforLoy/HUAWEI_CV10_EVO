# CV10 头显与手柄追踪验收记录（2026-12-13）

## 构建与设备

- 主仓库交接提交：`3fa25bd`。子模块分支 `cv10/rc9-local`，源码 `50efe03ae0e80cdd75e13dfd4ea8a979850e1587`；本地未推送，主仓库子模块指针未更新。
- 安装包：`org.cv10.monado.out_of_process.launcher_preview`，`0.1.4-rc.14`，arm64-v8a；覆盖安装成功并保留相机权限。APK SHA-256：`2deb63908ec7b3549a5ce730fec60ecfcde5fad14bb8bdd90ee6de1ddc34354d`；设备端摘要与本地一致。
- 设备：XREAL X4000，ADB `192.168.0.155:37195`；验收应用 Wolvic（`com.igalia.wolvic`）。
- 初始热状态为3、皮肤读数约56°C。关闭运行时与 Wolvic、熄屏冷却后，两次记录到 Thermal Status 0 且皮肤低于45°C（最低约43.9°C）。正确的空间模式 Wolvic 测试开始时，皮肤读数已升至约50°C；热状态保持0。

## 启动与验收结果

首次从主页直接打开 Wolvic 时，运行时日志为 `3DoF USB-IMU fallback`（`trackingRequested=0`），用户看不到手柄。停止定位后，在主页进入 **Huawei 6DoF kit**，选择「空间模式 · 头显与双手柄 6DoF」，再打开 Wolvic；新会话日志确认 `6DoF locator kit`、`trackingRequested=1`，左右均启用 Oculus Touch 映射。后续验收均先核对该模式。

第一轮实测 5 分钟（19:36:18–19:41:18）。用户报告头部左右探头时有连续平移；手柄小幅移动时主要原地旋转，跟踪断续并抖动。SLAM 诊断在观察窗前后从 `frames=852, poses=17148, queue=0` 增至 `frames=2108, poses=50876, queue=0`，约4.2张双目帧/秒，位姿查询持续增长。该稳定运行窗口没有触发自动重开。

测试间眼镜曾断开 USB。重新连接和启动空间模式时，SLAM 暂时无有效位姿，自动重开日志在19:48:34–19:48:47出现5次；19:48:53重新出现有效位姿。该恢复发生在套件页启动/重连阶段。稳定的 Wolvic 验收窗口内没有制造出一次头部丢踪，所以运行中丢踪后能否恢复仍待验证。

第二轮按用户要求提前结束，实际约2分58秒（19:51:51–19:54:49），聚焦手柄追踪。测试安排为分别单测左右柄，再双柄同时小幅移动；用户反馈整体仍断断续续，没有给出左右侧差异。该轮日志持续报告6DoF路径和双手 Touch 映射；SLAM 队列为0，位姿计数持续增长，未触发重开。Wolvic 启动阶段另有 `GeometryDrawable.cpp:58–59` 的 `GL_INVALID_VALUE` 和23 Hz渲染性能警告，尚未确认与手柄追踪症状有关。

**结论**：头部平移通过本轮用户观察；双手柄平移验收未通过。自动重开已在启动/重连期间触发且随后恢复位姿，稳定会话丢踪后的恢复尚未覆盖。

## 诊断资料与下一步

- 完整诊断日志在被 Git 忽略的 `.research/cv10-tracking-20261213-round1.log`、`.research/cv10-tracking-20261213-round2-complete.log`；第二轮早期日志另存 `.research/cv10-tracking-20261213-round2.log`。其中包含 Wolvic OpenXR 模式、Touch 映射、SLAM 计数与重开事件。
- 用户提供的官方 PC 资料位于 `D:\Program Files (x86)\HwPCVR Assistant`。`steamVRDriver\huaweiVR\bin\win64\HandlerDLL.dll` 的 SHA-256 为 `0269D56389E7C107CB46F668CA48E789BEFC07FC236C04ED00867EAB0EF98451`，与 `config\CheckFileIntergrity.xml` 的完整性清单一致；`vrglass-handler.xml` 和 `vrglass-handler-default.xml` 的 SHA-256 均为 `BACEE8F2C8ED799C287D14066630663C80313627C1BE7CF7DCE26FFC871E9FBD`。XML 含手柄灯点几何/法线与 IMU 标定，可作为后续对照资料。
- 官方 APK 目录 `F:\vr-sdks\HuaweiVR\Official APKs` 的 SHA-256：`VR手机手柄.apk` `E947FC358E9692358AC42CFE4A565C112F7FC9349DA693643F863D08AF98B3D2`；`华为vr sdk sever 3.5.0.82.apk` `E0AF366239D1C9C8AD384651A3173DFDFCCAC9BA221768F4DB6C5349101D1444`；`华为VR.apk` `0B67AEA288B8ACA30388B2D2931D2B08172275159732DA84258B51F59B2250D6`；`华为VR桌面.apk` `1E91F00D596C636C3F52DDDC494EE6B745CDF90BB3A0838FF203F9AE54B92DD3`；`华为VR视频.apk` `D34ADA2B296794F6BDD89E1426577AD42CB99A6AEE17758565AD10F5918CE5EA`。
- 后续验证按用户偏好改成以秒计的短测：先在套件页读取左右匹配帧数及 Z/步/弱拒收计数，再分别单测左右柄并测试双柄，记录各段时间和镜片观察。根据结果继续查短曝光帧送达率、灯点峰值及拟合重捕获。
