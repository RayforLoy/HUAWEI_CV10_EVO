# CV10 手柄选择、手机面板与 6DoF 追踪使用说明（2026-12-13）

本文记录当前 Monado CV10 预览版的手柄设备选择、手机虚拟手柄面板、长按菜单、无手柄 6DoF 开关、首页入口、Touch 默认映射与增强渲染光晕修复的实际行为，均以 2026-12-13 在 XREAL X4000 上安装验证的构建为准。手机屏幕截图保存在 [`research/evidence/`](../research/evidence/)。

## 构建与设备

- 运行时：`org.cv10.monado.out_of_process.launcher_preview`，`0.1.4-rc.14`（versionCode 117），arm64-v8a。源码分支 `cv10/rc9-local`（HEAD `50efe03ae`）加本次工作区改动（`Cv10ControllerRoles` 每手设备接口、主菜单复选框、套件追踪门控、prober 同时创建三类设备、虚拟手柄面板关闭态与长按切换、Touch 优先解析、中心锐化平滑过渡）。
- 安装包 SHA-256：`98e58e91590ebd510d31aba6722cb41bcb12db74a7f9a520b2eaa21f9f5d18b7`，设备端拉回比对一致。Android Debug 签名，覆盖安装需相同签名。
- 设备：XREAL X4000（Beam Pro），ADB 序列号示例 `192.168.0.155:37195`，无线端口会变化，断开时用 `adb mdns services` 重新查找。截图为手机内置屏截屏（1080×2400），时间为 21:26–21:30。

## 首页入口

Monado CV10 主页「设备」页的 Connection 区集中放了手柄相关入口：Huawei 6DoF 套件、CV10 蓝牙手柄、左右手当前分配、「手机操控 OpenXR 应用」（手柄选项）、「CF20 按键映射」和「手机手柄布局」。后两者原本只在「设置 → 输入」中，现在首页直达，设置页入口保留不变。录制头显按钮上方还有「截取头显画面」按钮：当前有头显画面时把当前帧保存为图片到相册的 `Monado CV10`（与手机面板上的截图按钮是同一实现），没有可截画面时会提示无画面可截。

![首页设备页顶部，录制头显上方新增截图按钮](../research/evidence/cv10-controller-20261213-screenshot-button.png)

![CV10 首页设备页](../research/evidence/cv10-controller-20261213-home-device.png)

![首页滚动后的手柄区，已含 CF20 按键映射与手机手柄布局按钮](../research/evidence/cv10-controller-20261213-home-buttons.png)

「CF20 按键映射」点按正面线稿上的按键逐项分配（触摸板按下、扳机、返回、音量 +/−、主页），可恢复默认：

![CF20 按键映射](../research/evidence/cv10-controller-20261213-cf20-mapping.png)

「手机手柄布局」进入全屏布局编辑器，可在左/右手布局间切换、拖动控件位置、试用全屏布局后返回：

![手机手柄布局编辑器](../research/evidence/cv10-controller-20261213-phone-layout.png)

## 每手设备选择

在「手机操控 OpenXR 应用」对话框中，左手和右手分别可选 **自动 / 关 / 手机 / CF20 / Huawei 6DoF 套件**，预览行会实时显示当前组合，点「保存」生效。对话框下方是默认勾选的「无手柄时也启用 6DoF 追踪」复选框（见下节）。

![手机操控 OpenXR 应用对话框](../research/evidence/cv10-controller-20261213-roles-dialog.png)

分配规则：

| 情况 | 行为 |
| --- | --- |
| 某手固定为具体设备 | 该手优先使用固定设备；套件、CFF20、手机三类设备同时由运行时创建，连接 6DoF 时仍可按固定值混搭（例如左 CF20、右手机，或左手机、右套件） |
| 固定设备未在线、无报告 | 该手回退到其他可用设备（套件对应侧、手机、CF20 依次）；明确选「关」的手不回退 |
| 某手为自动 | 套件已连接时用套件手柄；未连接时沿用原双手默认：手机单用时为右手，CF20 接入后 CF20 为右手、手机为左手 |
| 长按菜单「左右手互换」 | 两手互换固定值；有自动侧时该侧仍按自动解析，另一侧固定值随之交换 |

会话内连接、断开或交换设备以及报告过期（250 ms）仍通过 OpenXR 交互配置变化通知客户端，应用需按当前手部路径重新绑定。

## 手机关掉与长按菜单

两种方式把手机手柄关掉：主菜单两手都固定为非手机设备，或在长按菜单中选「手机手柄：关」/「关闭手机手柄」。关闭后，应用画面上的手机手柄按钮（含触控板、扳机和音量条）全部隐藏，输入也不再转发；屏幕中央只显示「手机手柄已关闭」提示页，手机传感器服务停止。

提示页上长按约 1 秒（或长按菜单键）会打开切换菜单，即使按钮被隐藏，切换控制的选项仍在：

- VR 指向 / Xbox 手柄 / 已配对 PC 布局（按当前和配对状态显示）
- 手机手柄：左手 / 右手，关时不出「关」项
- 无手柄时也启用 6DoF 追踪（带 ✓ 表示当前开启）
- 左右手互换、恢复控制

在正常面板上长按菜单键打开的是同一组选项（另有录制开关）。仅手动关闭（未在设置中排除手机）时，双击提示页中央也可直接恢复；设置已排除手机时双击或点「恢复控制」会打开上述切换菜单，选定左/右手后手机服务随即重新启用。菜单打开时当前触摸会被取消，不会把半截操作发给应用。

## 无手柄 6DoF 追踪开关

开关默认**开启**，位置有两处：手柄选项对话框的复选框，以及长按菜单中的切换项（开启时带 ✓）。

语义：只当两手都固定为具体设备且都不是套件（关/CF20/手机的任意组合）时，套件才算被「排除」。此时开关关闭则原生头设备不再判定 6DoF 能力、自动追踪也不启动，头追踪回落到 USB IMU 的 3DoF；开关开启则照常允许 6DoF 头部追踪，且追踪走不加载光学手柄模板的路径，不依赖实体手柄。任一手为自动或套件时不受此开关影响，行为与以前一致。在长按菜单里开启后会立即拉起追踪服务；原生头设备的能力判定在下一次会话创建时读取新值。

## 同期修正

- **默认映射 Oculus Touch**：左右手柄（手机、CF20、6DoF 套件）的交互配置解析默认优先 `/interaction_profiles/oculus/touch_controller`，给应用手部独立的 Touch 路径和输入；应用没有提供 Touch 绑定时才依次回退设备原生配置（Huawei/Daydream 等）和 Khronos Simple。二进制顺序已经反汇编核对：Touch → 设备名 → Huawei → Daydream → Generic → Simple。
- **中心锐化光晕**：2026-12-15 在 X4000 上做了增强模式开关 A/B，关闭中心锐化后浏览器平面的水波圆环消失。现已在 Android CV10 compositor 中硬禁用中心锐化，并从渲染质量对话框移除该开关；超采样尺寸和中心/外围视图合成保持独立。
- **内置手机模型朝向**：GLB 按设备坐标生成后在模型内往前旋转 90°（顶边朝前 −Z、屏幕朝上 +Y），竖握时顶部朝上、屏幕朝向使用者且与射线平行。只修改 GLB 本身，运行时位姿计算不变。

## 安装与设置保存

将运行时 APK 覆盖安装（需相同签名），在 Khronos OpenXR Runtime Broker 中选择 **Monado CV10 Preview**（`org.cv10.monado.out_of_process.launcher_preview`）。手柄选择、6DoF 开关等设置保存在运行时私有偏好（`cv10_controller_roles`：`left_device`、`right_device`、`phone`、`phone_hand`、`sixdof_no_controllers`），重新打开 OpenXR 应用后继续生效。

## 已知限制与待验证

- Decor 内嵌面板（悬浮窗不可用时的回退路径）不显示 6DoF 开关项；悬浮窗主路径不受影响。
- 第三方 OpenXR 应用中长按菜单回归待复测：恢复代码后已在手机机制上验证对话框与面板编辑器，长按菜单在真实 VR 会话中的弹出待确认，诊断标签为 `Cv10PhonePadOverlay`、`Cv10PhonePad`、`Cv10PhonePadConnection`。
- 平托式顶部朝前瞄准（top-edge 模式）与竖握的模型呈现不同，当前 GLB 朝向按竖握+射线平行的期望制作。

## 运行时日志录制与共享

在「设置 → 诊断」中点「录制运行时日志」即可开始录制：运行时进程自身的日志（`*:I`）会写入应用专属目录 `Android/data/<包名>/files/logs/monado-<日期时间>.log`，单文件约 4 MB 自动轮转、最多保留 4 个，录制中页面会显示当前文件路径。再次点「停止录制日志」结束；开关状态会被记住，运行时服务重启后若仍为开启会自动续录，适合在问题系统上先开录制再复现黑屏或会话启动失败。Android 的日志按 UID 隔离，本功能记录的是运行时服务进程的日志，不包含第三方应用进程内的日志。

在问题系统上复现黑屏或启动失败时，按以下步骤留证：

1. 打开 Monado CV10 主页 →「设置」→「诊断」→「录制运行时日志」；按钮变为「停止录制日志」，下方显示当前文件的完整路径。
2. 不停录制，直接打开目标应用并复现问题（例如出现 OpenXR 启动失败提示或镜片黑屏），停留几秒让运行时把失败原因写进日志。
3. 回到「设置 → 诊断」，点「停止录制日志」结束本次录制（继续录一会儿再停也可以，轮转文件会保留最近四份）。
4. 点「共享运行时日志」，在文件选择对话框中勾选本次时段对应的文件（文件名含日期时间、大小增长的那份优先），点「共享所选日志」发给开发者；或者用电脑拉取：`adb pull /sdcard/Android/data/org.cv10.monado.out_of_process.launcher_preview/files/logs/`。
5. 把日志文件发回来，并附上现象：哪台设备、哪个应用、黑屏前最后看到的画面或提示文字。

录制开关保持开启时，运行时服务重启后会自动续录到新文件；不需要时记得点停。日志在应用专属目录中，卸载运行时会被删除，取证后先导出再卸载。

已有日志文件时，诊断页会出现「共享运行时日志」按钮，点击后先弹出文件选择对话框（列出每个日志文件名与大小，默认全选，可取消勾选不需要的），点「共享所选日志」再打开系统分享面板（文件提供者仅授权该 `logs/` 目录）：

![诊断页的日志录制与共享按钮](../research/evidence/cv10-controller-20261213-diagnostics.png)

![共享前选择日志文件](../research/evidence/cv10-controller-20261213-log-select.png)

![系统分享面板发送所选日志](../research/evidence/cv10-controller-20261213-log-share.png)

也可直接用电脑拉取：`adb pull /sdcard/Android/data/org.cv10.monado.out_of_process.launcher_preview/files/logs/`。注意日志在应用专属目录中，卸载运行时会被删除，取证前先导出。

## 诊断资料

- 截图：`research/evidence/cv10-controller-20261213-home-device.png`、`cv10-controller-20261213-home-buttons.png`、`cv10-controller-20261213-roles-dialog.png`、`cv10-controller-20261213-cf20-mapping.png`、`cv10-controller-20261213-phone-layout.png`、`cv10-controller-20261213-screenshot-button.png`、`cv10-controller-20261213-diagnostics.png`、`cv10-controller-20261213-log-select.png`、`cv10-controller-20261213-log-share.png`。
- 构建日志：`.research/godot43/monado-restore-build.log`（恢复构建）、`monado-touch-default-build*.log`（Touch 解析）、`monado-halo-build*.log`（光晕）。设备端结论以拉回 APK 哈希核对为准。
