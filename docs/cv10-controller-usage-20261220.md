# CV10 手柄、6DoF 套件与 3D Home 状态栏使用说明（2026-12-20）

本文是 2026-12-20 本地发布包的使用教程，介绍如何安装运行时、授予 USB 权限、选择每手设备、切换 6DoF 套件模式、在 3D Home 中操作，以及收集诊断日志。文中图片均为界面示意，不包含具体设备地址或网络信息。

## 一、安装

发布包目录中包含六个 APK 和本说明 PDF。把手机连接到电脑并确认 `adb devices` 能看到设备后，在发布包目录执行：

```shell
adb install -r runtime_broker-1.0.0-release.apk
adb install -r MonadoCV10-launcher_preview.apk
adb install -r Wolvic-aosp-arm64-gecko-generic-release-signed.apk
adb install -r MoonlightXR-cv10-sbs-release.apk
adb install -r vr-media-player33.apk
```

也可以把 APK 传到手机后逐个点击安装。运行时与客户端覆盖安装时必须保持原签名；Wolvic、vr-media-player 使用 `CN=CV10 Local Release` 签名，运行时使用 Android Debug 签名。

安装完成后打开 **Khronos OpenXR Runtime Broker**，在运行时列表中选择 **Monado CV10 Preview**（包名 `org.cv10.monado.out_of_process.launcher_preview`）。之后从桌面图标或 Broker 打开 Monado CV10，即可进入首页。每手设备、手机当前手等设置保存在运行时私有偏好，重新打开 OpenXR 应用后继续生效。

## 二、连接眼镜与 6DoF 套件

首页「设备」页顶部集中显示连接与授权入口。把眼镜和 6DoF 套件接入手机后，系统会分别弹出 USB 授权对话框：

![6DoF Kit USB 授权对话框](../research/evidence/cv10-controller-20261220-kit-permission.png)

点击「确定」允许访问。尚未授权时，页面顶部的眼镜授权卡片提供「允许访问眼镜」与「允许访问 6DoF Kit」两个按钮，两个按钮逻辑相同但对应不同的 USB 设备。授权完成后卡片显示「眼镜已就绪」，并提供「打开应用」入口：

![首页设备页：眼镜已就绪与连接状态](../research/evidence/cv10-controller-20261220-home-clear.png)

授权后，页面会显示当前输出、运行时、USB 连接状态以及每手设备分配。向下滚动可看到全部手柄入口：

![首页设备页的手柄入口](../research/evidence/cv10-controller-20261220-home-buttons.png)

- **Huawei 6DoF 套件**：进入套件模式与诊断页。
- **CF20 蓝牙手柄**：查看 CF20 蓝牙手柄状态。
- **OpenXR 手柄映射**：设置每手设备，以及头部 6DoF 与套件手柄 6DoF 两个开关。
- **CF20 按键映射**：点按正面线稿逐项分配按键。
- **手机手柄布局**：进入全屏布局编辑器，拖动控件位置。

首页不显示截屏/录制头显按钮；在 OpenXR 会话中，从手机面板操作。

## 三、选择每手设备

在首页点击「OpenXR 手柄映射」，左手和右手分别可选 **自动 / 关闭 / 手机 / CF20 / Huawei 6DoF 套件**。预览行会实时显示当前组合，点「保存」生效。

保存映射或两个 6DoF 开关后，如果 6DoF Kit 已经在 Tracking，正在运行的定位不会自动切换路由：请先在套件页点「停止当前定位」再重新开始，或重启应用（重新进入首页）让 6DoF Kit 用新映射重新启动。映射保存后首页「连接状态」下的预览行会立即更新，但日志里的路由要以重启后的 `tracking route` 行为准。

![OpenXR 手柄映射对话框](../research/evidence/cv10-controller-20261220-roles-dialog.png)

| 情况 | 行为 |
| --- | --- |
| 某手固定为具体设备 | 该手优先使用固定设备；套件、CF20、手机三类设备同时由运行时创建，连接 6DoF 时仍可混搭 |
| 固定设备未在线、无报告 | 该手回退到其他可用设备；明确选「关闭」的手不回退 |
| 某手为自动 | 手机固定到另一手时，自动手交给 CF20，CF20 随手机一起换到对面；CF20 不在线时回退套件。未固定手机时：套件已连接用套件手柄，未连接沿用原双手默认（手机单用为右手，CF20 接入后 CF20 右手、手机左手） |

手机面板长按菜单的「手机手柄：左手 | 右手」与首页的每手设备选择是同一套分配：切换手机所在的手时，CF20 会跟着换到另一只手，不会被丢弃或与手机抢同一只手。CF20 的按键映射（Touch 的 A/B 与 X/Y）跟随它当前所在的手。

对话框下方的「头部 6DoF 追踪（套件 SLAM）」与「套件手柄报告 6DoF（关闭则用 3DoF 模拟手臂）」两个复选框，与 6DoF 套件页的三种模式是同一组设置，任一处修改都会同步写回另一处。长按菜单中的同名切换按钮已移除。会话内连接、断开、交换设备以及报告过期（250 ms）仍通过 OpenXR 交互配置变化通知客户端。

### 连接 CF20 蓝牙手柄

在首页「设备」页点击「CF20 蓝牙手柄」进入配对页（「设置 → 手柄与输入 → CV10 蓝牙手柄」打开的是同一页面）。页面顶部是蓝牙地址输入框，下面依次是扫描、配对、Android 系统配对、链路诊断与停用按钮：

![CF20 蓝牙手柄配对页](../research/evidence/cv10-controller-20261220-cf20-page.png)

1. 确认手机蓝牙已打开，按一下 Home 键唤醒 CF20 手柄。
2. 点「SCAN FOR CF20」。首次使用按系统提示允许「附近设备 / 蓝牙」权限（Android 11 及以下为位置权限）；扫描持续约 15 秒。
3. 在结果列表点选你的手柄，地址会自动填入输入框。可识别名称前缀 `HUAWEI CF20`、`Huawei Controller`、`Testmotion`，或广播 CF20 私有服务的设备；也可以直接手动输入 `XX:XX:XX:XX:XX:XX` 格式的蓝牙地址。
4. 点「PAIR AND USE · 配对并选用」。下方状态显示手柄报告、电量与按键数据即连接成功；地址会保存，之后新建 OpenXR 会话时自动连接。
5. 直连失败时点「PAIR IN ANDROID · Android 系统配对」，在系统弹窗确认配对（等提示「已配对」）后，再点「PAIR AND USE · 配对并选用」。
6. 点「CF20 LINK AND CALIBRATION · 连接与校准诊断」可查看链路状态、报告频率、原始包、四元数、按键、触控与电量，用来确认手柄是否在线。
7. 不再使用 CF20 时点「DISABLE CONTROLLER · 停用」会清除已保存的地址，重启 OpenXR 会话后生效。
8. 首次连接时把手柄前端沿视线水平指向前方。使用中想调整正前方，面向目标、手柄前指，长按 Home 约 1 秒即可回正；在 3D 启动器内会同时回正菜单与指针。
9. 要在 OpenXR 应用中使用 CF20，还要在首页「OpenXR 手柄映射」把对应手设为 **CF20** 或 **自动**（默认自动时 CF20 接入后占右手、手机占左手；手机固定到一手时 CF20 自动换到另一只手）。如果两手都固定为 Huawei 6DoF 套件，CF20 不会参与。

### CF20 按键映射与手机布局

「CF20 按键映射」可逐项分配触摸板按下、扳机、返回、音量 +/−、主页键，并可恢复默认：

![CF20 按键映射](../research/evidence/cv10-controller-20261213-cf20-mapping.png)

「手机手柄布局」进入全屏布局编辑器，可在左/右手布局间切换、拖动控件位置、试用全屏布局后返回：

![手机手柄布局编辑器](../research/evidence/cv10-controller-20261213-phone-layout.png)

## 四、6DoF 套件模式

在首页点击「Huawei 6DoF 套件」进入套件页。页面提供三种模式，且不再显示「手柄左右分配设置」；每手分配统一在首页完成。

![6DoF 套件页的三种模式与当前追踪状态](../research/evidence/cv10-controller-20261220-kit-page.png)

| 模式 | 头部 | 手柄 |
| --- | --- | --- |
| 官方 HUAWEI · 头部 6DoF + 双手柄 6DoF | 官方 6DoF | 套件手柄 6DoF |
| 官方 HUAWEI · 头部 6DoF + 双手柄 3DoF 模拟手臂 | 官方 6DoF | 3DoF 人工手臂 |
| 纯 3DoF · 头部 3DoF + 双手柄 3DoF | USB IMU 3DoF | 套件手柄 IMU/按键 3DoF |

第一种模式所需的原厂手柄追踪模块（HandSDK 与 SNPE 模型）已随 APK 分发，首次启动官方 6DoF 时自动解包，无需再手动导入。套件手柄摇杆按 OpenXR / Oculus Touch 约定输出（右正、上正）；手机手柄与 CF20 的轴向保持原样。

纯 3DoF 模式不启动 SLAM，不读取相机位姿。UVC 流会保持提交但每一帧都丢弃；这只是定位固件给手柄 IMU 供时钟的条件，不产生 6DoF 位姿。日志中可确认：`pure 3DoF HID left=true right=true`、`readHand hidFresh=true hand6Dof=false`、`CV10 tracking path: 3DoF USB-IMU fallback`。

切换模式前请先退出 VR 应用并停止当前定位。页面下方还提供模拟手臂高度微调、USB/相机设备刷新、HID 采样、套件校准和实时头显 SLAM 诊断入口。

## 五、3D Home 与手机面板

在首页「应用」页点击「打开 3D 启动器」进入 3D Home。3D Home 顶部状态栏改为图标样式：去掉分界线和深色条带，依次显示手机、左套件手柄、右套件手柄与 CF20 的图标和电池档位；手机充电时显示闪电图标。左右手柄使用 Meta XR 同款轮廓图标，电池档位图标同样来自 Meta XR 状态栏。

下面是从头显截屏的 3D Home 画面（左右眼并排，已裁去周围黑边）：顶部为图标状态栏，面板列出已安装的 XR 应用。会话中可从手机手柄面板的「截图」按钮或长按菜单的「截屏头显」保存当前头显画面，文件位于手机的 `Pictures/Monado CV10/`。

![3D Home 头显画面截屏（双目并排）](../research/evidence/cv10-controller-20261220-xr-3dhome.png)

3D Home 里的手柄射线宽度由 2 mm 加粗到 4 mm，命中面板时的光标光斑直径放大到原先的两倍，斜视面板时更容易看清指向。

3D Home 会画出实际的手柄外形：CF20 蓝牙手柄和两只 6DoF 套件手柄都有随运行时分发的模型，握持点为原点、按键朝上，不需要再手动导入 GLB 文件。手机手柄的模型由运行时程序化生成，一直可用。

手机侧在 3D Home 会话中显示控制面板或底部 Dock。未把手机指定为活动手柄时，只保留底部 Dock 与「长按菜单」提示；截屏、录制和手柄操作需要从会话菜单或已指定的手机手柄进行：

![3D Home 会话中的底部 Dock](../research/evidence/cv10-controller-20261220-3d-home-phone.png)

把左手或右手指定为「手机」后，会出现完整手机手柄面板：

![3D Home 中的手机手柄面板](../research/evidence/cv10-controller-20261220-phone-panel.png)

面板上的「截图」按钮保存当前头显画面；「长按菜单」打开会话菜单。菜单包含：

- **录制头显 | 截屏头显**：并排一行。
- **手机手柄：左手 | 右手**：并排切换，当前手高亮；切换后 CF20 换到另一只手。
- **手机手柄：关**（仅手机仍是活动手柄时显示）。
- **熄屏**。
- **退出当前应用**：红色危险样式，固定在底部。

原先的「无手柄时也启用6DoF追踪 / 使用6DoF追踪」按钮已从长按菜单移除。是否启用头部 6DoF 与双手柄 6DoF 由「OpenXR 手柄映射」对话框和 6DoF 套件页的模式选择共同决定，两处保持同步。

### 回正

6DoF 套件手柄和 3DoF 手柄长按 Home 时，运行时会重新读取当前头显朝向并重置射线与模型方向。头显转到左边后再回正，射线会指向当前正前方，不会继续偏右。手机面板上拖停 2 秒与长按 Home 等效；Menu 键保持原功能，不触发回正。

CF20 第一次给出可用姿态时也会读取当前头显朝向，射线初始就指向用户正在看的方向，不必先长按 Home 才回正。读到的朝向在下次回正前保持不变；此前保存过的 CF20 校准偏航只在头显姿态尚未到达的短时间内兜底，不再顶替实时朝向，因为保存下来的方位属于保存那一刻的头显姿态。

在 Wolvic 等 OpenXR 应用里长按 Home 时，整个 XR 画面会按当前头部姿态重新朝向面部（含俯仰与翻滚），仰躺看天花板时画面会转到脸的正前方，即允许躺卧模式，与 Oculus 长按 Home 一致；不再只绕竖直轴旋转。

### 3D Home 状态栏说明

- 状态栏在图标旁显示电量百分比（手机、左右套件手柄、CF20），读不到时显示 `--`。
- 手机电量来自 `ACTION_BATTERY_CHANGED`，套件手柄电量来自 `Cv10KitTrackingService`，CF20 电量来自 `Cv10ControllerReader`。
- 电量档位沿用 Meta XR 的 10/25/50/75/满格规则；未知电量显示为空档。
- 官方华为 APK 中有控制器与低电量图标，但没有匹配的左右手柄轮廓图标，因此左右图标使用 Meta XR 同款资源。

## 六、诊断与日志

在「设置 → 诊断」中可录制运行时日志、查看共享日志，并保存运行时版本信息：

![诊断页的日志录制与共享按钮](../research/evidence/cv10-controller-20261213-diagnostics.png)

点「录制运行时日志」后，日志写入 `Android/data/<包名>/files/logs/monado-<日期时间>.log`，单文件约 4 MB 自动轮转、最多 4 个。复现问题后点「停止录制日志」，再点「共享运行时日志」选择文件并发送：

![共享前选择日志文件](../research/evidence/cv10-controller-20261213-log-select.png)

![系统分享面板发送所选日志](../research/evidence/cv10-controller-20261213-log-share.png)

也可直接拉取：

```shell
adb pull /sdcard/Android/data/org.cv10.monado.out_of_process.launcher_preview/files/logs/
```

日志属于运行时服务进程，不包含第三方应用进程内部日志；卸载运行时会删除这些文件，取证前先导出。

双手都映射到 Huawei 6DoF 套件并重启定位后，可用 `Cv10HandSdkProbe` 与 `Cv10TrackingPerf` 确认官方手柄光学追踪：出现 `official hand pose queries=… results=… left=tracked right=tracked`、`hand_result_hz` 约 40–170 表示原厂 HandSDK 正在输出双手 6DoF 位姿；某手停在 `imu`（`hand_state=255`）表示该手柄当前未被摄像头捕捉，只回退到 IMU 姿态。仅看首页映射行不足以判断路由已切换。

## 七、版本与校验

- 运行时：`org.cv10.monado.out_of_process.launcher_preview`，`0.1.4-rc.23`（versionCode 125），arm64-v8a。
- 运行时 APK SHA-256：`7512375875e314e36b90133557087e9c57ce448bb223a09741230a2f1ead5eb3`。
- Monado 子模块提交：`0b909474a`（标签 `v0.1.4-rc.23`）。
- Wolvic 提交：`cca8e3989962959d026b858b09602994f96e78f5`，versionCode `203540149`，签名仍为 `CN=CV10 Local Release`。
- 发布包完整校验值见同目录 `SHA256SUMS.txt`。

## 八、已知限制

- 官方华为 APK 没有可直接复用的左右手柄轮廓图标；当前左右图标来自 Meta XR 同款资源。
- 3D Home 状态栏显示电量档位图标，并在旁边给出数字百分比。
- 纯 3DoF 模式依赖 UVC 流保持提交才能驱动手柄 IMU；这是当前定位固件的行为，不是 SLAM 追踪。
