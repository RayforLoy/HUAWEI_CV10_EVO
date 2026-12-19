# CV10 手柄、6DoF 套件与 3D Home 状态栏使用说明（2026-12-20）

本文记录 2026-12-20 本地发布包中 Monado CV10 预览运行时的实际行为：首页 6DoF Kit 授权入口、每手设备分配、6DoF 套件第三项纯 3DoF 模式、长按 Home 回正、3D Home 图标状态栏，以及 Wolvic 的手机手柄 AIDL 修复。验证设备为 XREAL X4000（Beam Pro），无线 ADB 端点示例 `192.168.0.155:5555`。

## 构建与版本

- 运行时：`org.cv10.monado.out_of_process.launcher_preview`，`0.1.4-rc.14`（versionCode 117），arm64-v8a。
- Monado 子模块提交：`c756583088d4e034be7adb95d7050f3b73804c1b`。
- 运行时 APK SHA-256：`b2fc0cbc2485d65a759eac117c54aaee6cd608d263f844e85d4251def7de5db4`。
- 签名：Android Debug，覆盖安装需相同签名。
- Wolvic 提交：`cca8e3989962959d026b858b09602994f96e78f5`，versionCode `203540149`，签名仍为 `CN=CV10 Local Release`。

## 首页入口与授权

Monado CV10 主页「设备」页集中放置手柄与授权入口：

- 「连接眼镜」下方是「允许访问6DoF Kit」。该按钮只在 **6DoF Gaming Kit Par-CG012 已连接但尚未授权** 时出现；已授权或未连接时隐藏。它与「允许访问眼镜」分别申请 USB 权限，授权动作只影响当前设备。
- Huawei 6DoF 套件、CV10 蓝牙手柄、左右手当前分配、「手机操控 OpenXR 应用」、「CF20 按键映射」与「手机手柄布局」仍在首页直达。
- 6DoF 套件页中的「手柄左右分配设置」已移除；每手设备分配统一保留在首页。
- 首页不显示截屏/录制头显按钮。需要在会话内截屏或录制时，打开手机面板长按菜单操作。

## 每手设备选择

在「手机操控 OpenXR 应用」对话框中，左手和右手分别可选 **自动 / 关 / 手机 / CF20 / Huawei 6DoF 套件**。预览行实时显示当前组合，点「保存」生效。

| 情况 | 行为 |
| --- | --- |
| 某手固定为具体设备 | 该手优先使用固定设备；套件、CF20、手机三类设备同时由运行时创建，连接 6DoF 时仍可混搭 |
| 固定设备未在线、无报告 | 该手回退到其他可用设备；明确选「关」的手不回退 |
| 某手为自动 | 套件已连接时用套件手柄；未连接时沿用原有手机/CF20 默认映射 |

会话内连接、断开、交换设备以及报告过期（250 ms）仍通过 OpenXR 交互配置变化通知客户端。

手机关掉可在主菜单把两手固定为非手机设备，或在长按菜单选「手机手柄：关」。关闭后手机面板只保留底部 Dock，输入不再转发。

长按菜单现有选项：

- **录制头显 | 截屏头显**：并排一行。
- **手机手柄：左手 | 右手**：并排切换，当前手高亮。
- **手机手柄：关**（仅手机仍是活动手柄时显示）。
- **熄屏**。
- **退出当前应用**：红色危险样式，固定在底部。

原先的「无手柄时也启用6DoF追踪 / 使用6DoF追踪」按钮已从长按菜单移除。是否启用头部 6DoF 现在由每手设备分配和 6DoF 套件页的模式选择决定。

## 6DoF 套件第三项：纯 3DoF

6DoF 套件页第三项为：

> 纯 3DoF · 头部 3DoF + 双手柄 3DoF（无 SLAM / 不处理摄像头画面）

该模式的行为：

- 头部只使用 USB IMU 的 3DoF，不启动 SLAM、不读取相机位姿。
- 套件左右手柄仍由 HID 报告驱动，IMU 与按键可用。
- UVC 流会保持提交但每一帧都丢弃；这只是定位固件给手柄 IMU 供时钟的条件，不产生 6DoF 位姿。
- 日志确认：`pure 3DoF HID left=true right=true`、`readHand hidFresh=true hand6Dof=false`、`CV10 tracking path: 3DoF USB-IMU fallback`。

前两项仍是官方头部 6DoF：第一项带套件手柄 6DoF，第二项手柄保持 3DoF 人工手臂。

## 长按 Home 回正

6DoF 套件手柄和 3DoF 手柄长按 Home 时，运行时会重新读取当前头显朝向并重置射线与模型方向。头显转到左边后再回正，射线会指向当前正前方，不会继续偏右。上拖停 2 秒与长按 Home 等效。Menu 键保持原功能，不触发回正。

## 3D Home 图标状态栏

3D Home 顶部状态区改为图标样式：

- 去掉状态区与内容之间的分界线，也去掉了独立的深色条带。
- 顶部依次显示手机、左套件手柄、右套件手柄与 CF20 的手柄图标和电池档位；手机充电时显示闪电图标。
- 左右手柄使用 Meta XR 同款轮廓图标；官方华为 APK 中未找到匹配的左右手柄轮廓图标，因此按约定采用 Meta XR 同款。电池档位图标同样来自 Meta XR 状态栏。
- 手机图标为按同风格绘制的矢量图标；电池档位与实际电量对应，未知电量显示为空档。
- 状态区与应用内容之间加大垂直间距；标题、模式按钮和应用卡片整体下移，卡片行距重新压缩以保留底部分页空间。

状态栏只绘制图标，不再显示 `PHONE 80%` 一类文字。电量来源分别是 `ACTION_BATTERY_CHANGED`（手机）、`Cv10KitTrackingService`（套件左右手柄）与 `Cv10ControllerReader`（CF20）。

## Wolvic AIDL 修复

本地 Wolvic 分支补充了 `ICv10PhonePad.currentPhoneHand()` 与 `ICv10PhonePad.switchPhone(int hand)`，并关闭 release 的 minify/shrink 以保留 AIDL 接口。新 APK 的 `classes7.dex` 中可检索到这两个方法名；签名与旧包一致，可直接覆盖安装。

## 安装与设置保存

按以下顺序覆盖安装（均需保持原签名）：

```shell
adb install -r runtime_broker-1.0.0-release.apk
adb install -r MonadoCV10-launcher_preview.apk
adb install -r Wolvic-aosp-arm64-gecko-generic-release-signed.apk
adb install -r MoonlightXR-cv10-sbs-release.apk
adb install -r vr-media-player33.apk
```

在 Khronos OpenXR Runtime Broker 中选择 **Monado CV10 Preview**。每手设备、手机当前手等设置保存在运行时私有偏好，重新打开 OpenXR 应用后继续生效。

## 运行时日志录制与共享

在「设置 → 诊断」中点「录制运行时日志」开始录制，日志写入 `Android/data/<包名>/files/logs/monado-<日期时间>.log`，单文件约 4 MB 自动轮转、最多 4 个。复现问题后点「停止录制日志」，再用「共享运行时日志」选择文件并发送；也可直接拉取：

```shell
adb pull /sdcard/Android/data/org.cv10.monado.out_of_process.launcher_preview/files/logs/
```

日志属于运行时服务进程，不包含第三方应用进程内部日志；卸载运行时会删除这些文件，取证前先导出。

## 已知限制

- 官方华为 APK 没有可直接复用的左右手柄轮廓图标；当前左右图标来自 Meta XR 同款资源。
- 3D Home 状态栏只显示电量档位，不显示小数百分比；档位映射沿用 Meta XR 的 10/25/50/75/满格规则。
- 纯 3DoF 模式依赖 UVC 流保持提交才能驱动手柄 IMU；这是当前定位固件的行为，不是 SLAM 追踪。
