# CV10 手柄选择、手机面板与 6DoF 追踪使用说明（2026-12-13）

本文记录当前 Monado CV10 预览版的手柄设备选择、手机虚拟手柄面板、长按菜单、无手柄 6DoF 开关、首页入口、Touch 默认映射与增强渲染光晕修复的实际行为，均以 2026-12-13 在 XREAL X4000 上安装验证的构建为准。手机屏幕截图保存在 [`research/evidence/`](../research/evidence/)。

## 构建与设备

- 运行时：`org.cv10.monado.out_of_process.launcher_preview`，`0.1.4-rc.14`（versionCode 117），arm64-v8a。源码分支 `cv10/rc9-local`（含 `Cv10ControllerRoles` 每手设备接口、主菜单复选框、套件追踪门控、prober 同时创建三类设备、套件映射下手机面板仅保留底部 Dock、长按菜单精简、左右手并排切换并高亮当前手、录制/截屏并排、保留顶部避让与底部退出、上拖回正与长按 Home 等效、Touch 优先解析、中心锐化平滑过渡）。
- 安装包 SHA-256：`d56c2ec6f0e65d2555732fedac8d208ff1ce813cb5e28acebe265359bc9239f2`（长按菜单左右手并排高亮、录制/截屏并排、保留顶部避让与底部退出；仅 Home 键长按回正，Menu 保持原功能）。Android Debug 签名，覆盖安装需相同签名。
- 设备：XREAL X4000（Beam Pro），ADB 序列号示例 `192.168.0.155:37195`，无线端口会变化，断开时用 `adb mdns services` 重新查找。截图为手机内置屏截屏（1080×2400），时间为 21:26–21:30。

## 首页入口

Monado CV10 主页「设备」页的 Connection 区集中放了手柄相关入口：Huawei 6DoF 套件、CV10 蓝牙手柄、左右手当前分配、「手机操控 OpenXR 应用」（手柄选项）、「CF20 按键映射」和「手机手柄布局」。后两者原本只在「设置 → 输入」中，现在首页直达，设置页入口保留不变。桌面/首页不显示截屏或录制头显按钮：要在应用前台录制或截屏时，从手机面板的长按菜单操作，其中「截屏头显」紧跟在「录制头显」下方（当前有头显画面时把当前帧保存为图片到相册的 `Monado CV10`）。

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

会话内连接、断开或交换设备以及报告过期（250 ms）仍通过 OpenXR 交互配置变化通知客户端，应用需按当前手部路径重新绑定。

## 手机关掉与长按菜单

把手机手柄关掉有两种方式：主菜单两手都固定为非手机设备（如套件映射），或在长按菜单中选「手机手柄：关」。关闭后应用画面上的手机面板只保留底部的一条 Dock（音量/长按菜单），标题、提示、触控板、扳机和其余按钮全部隐藏，输入不再转发，手机传感器服务停止。

在 Dock 上长按 1 秒打开菜单，选项精简为：

- **录制头显 | 截屏头显**：并排一行，各占一半宽度
- **手机手柄：左手 | 右手**：并排切换按钮，当前手以蓝色高亮显示；手机已关时两个按钮都不高亮，且不显示「关」项
- **手机手柄：关**（仅手机仍是活动手柄时显示）
- **无手柄时也启用 6DoF 追踪**（带 ✓ 表示当前开启）
- **熄屏**
- **退出当前应用**：红色危险样式，固定在菜单最底部

菜单顶部保留 64dp 避让，避开手机摄像头和状态栏区域；底部退出按钮通过弹性空白推到屏幕下方并保留 24dp 底边距。选定左/右手后手机服务随即重新启用，完整面板恢复显示。正常手机面板上长按打开的是同一组菜单（另按当前模式显示 VR 指向 / Xbox 手柄 / 已配对 PC 布局）；Xbox 手柄/Windows XInput 模式只在手机是当前活动手柄时出现，手机已关时不显示。原「关闭手机手柄」「继续使用」「恢复控制」「左右手互换」等重复或含义冲突的条目已移除，左右手直接由「手机手柄：左手/右手」指定。菜单打开时当前触摸会被取消，不会把半截操作发给应用。

### 各模式与按钮说明

- **VR 指向手柄**：默认模式，手机作为 6DoF/Touch 兼容手柄（扳机、ABXY、摇杆、菜单/主页键），与 CF20、套件并存。
- **Xbox 手柄**：手机横屏显示完整 Xbox 布局（LT/LB/RB/RT、十字键、ABXY、双摇杆、View/Menu/L3/R3），输入只通过 OpenXR 的 `/user/gamepad`（`/interaction_profiles/microsoft/xbox_controller`）交给应用；没有绑定该交互配置的应用（Wolvic 等普通 VR 应用）不会有反应，也不会注入 Android 系统或普通手游。
- **Windows XInput · 已配对电脑**：把同一 Xbox 布局通过局域网 TCP 发给已配对的电脑端接收器，未配对时不显示。
- **上拖停 2 秒回正**：与长按 Home 效果一致，同时重置激光指向与视角；Dock 提示不再显示长按 Home 文字。
- **熄屏**：把手机面板窗口亮度降为 0，应用画面继续运行；轻点屏幕任意位置恢复（仍保持原来的 Dock-only 或完整面板状态）。
- **截屏头显 / 录制头显**：仅对前台头显画面生效；截屏保存到相册 `Monado CV10`，录制输出视频文件。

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
