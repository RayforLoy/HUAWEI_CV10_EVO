# CV10 黑屏后只能拔插恢复

Fold7 接原厂线时，曾在系统桌面、PiliPlus 和原版 Hello XR 都持续提交外显画面的情况下拍到右镜全黑。眼镜仍回开屏 `OK`，IMU 仍上报。复位 Android 外显电源、禁用再启用该外显、单独重发眼镜开屏及软件 USB 重枚举均曾失败。2026 年 11 月 29 日的一次复现，只重接眼镜端后，同一 Hello XR 进程恢复出画，Android 外显逻辑 ID 从 23 变为 24，眼镜 IMU 设备时钟从约 889.8 秒回到 10.5 秒。11 月 26 日另一次也记录到类似的显示重新枚举和 IMU 时钟重起。2026 年 12 月 4 日，用户再次报告黑屏后须物理拔插才恢复。该次发作尚无与镜片同步的底层日志。 [两次 Fold7 实拍与重接对照](device-openxr-check.md#原厂线重接时的黑屏)

## 已定位的范围

同一个 OpenXR 会话无需重启即可恢复，系统镜像桌面也能复现黑屏。优先查手机 DP 输出、原厂线盒和眼镜的 DP 接收与面板恢复。有效 IMU 和开屏应答分别证明 USB 传感器和控制路径仍工作。拔插同时影响 DP 热插拔、CC/PD 协商、USB 枚举和眼镜设备状态。IMU 时钟重起可证明传感路径重新初始化，单靠这个读数无法确认供电电压是否跌到复位阈值。 [Fold7 原厂线与直连 DP 对照](../research/evidence/fold7-original-vs-direct-dp.txt)

Fold7 普通无线 ADB 可读取外显是否枚举、活动模式和系统图层。在 SM-F9660 构建 F9660ZCUDBZJ9 上，shell 读取 DRM 外显状态、三星 `dp_error_info` 和 `dmesg` 均受限，但 `adb bugreport` 能留存三星 DP 驱动事件。12 月 4 日采到一次重新接入，驱动依次报告断开、连接、HPD high、HBR2 四通道、两阶段训练成功和出流，Android 最后枚举为外显 204、3200×1600 @ 90 Hz。该次只记录到重连过程，故障起点和镜片结果仍待同轮采集。 [12 月 4 日驱动摘录](../research/evidence/fold7-cv10-dp-reconnect-20261204.txt)

`cmd display power-off/power-reset` 是 Android 外显电源覆盖。Monado 的按钮已测得 SurfaceFlinger ON→OFF→ON，外显逻辑 ID 保持 137，仍需验证此类操作是否发出真实 HPD 或重训。历史对照中 USB 角色切换失败，软件 USB 重置也曾保留眼镜时钟和 DP 外显，且未恢复镜片。 [原厂线原始只读实验](cv10-original-cable-handoff-20261126/evidence.txt) · [Android 外显电源命令](https://android.googlesource.com/platform/frameworks/base/+/master/services/core/java/com/android/server/display/DisplayManagerShellCommand.java#111)

## 眼镜固件里的恢复路径

以下偏移均来自眼镜主板 `CV10AC10.0.1.357` 的 `halliday.dfu`。样本 SHA-256 为 `85579969f7362cc9acf894cd351d54328763b1a6819c0953c64857a5d1aae7e8`。线盒 `C9.53.6` 使用独立固件。

**自动恢复分派提前丢失原因。** 周期显示任务在 `0x6DF51` 调用检测函数，函数会置位 RAM `0x2004AD5D`。返回后 `0x6DF59` 清零该字节，`0x6DF5D` 读回，`0x6DF61` 因此跳过显示桥、MIPI 或 HPD 的恢复分支。Thumb 局部回放中，预置值 0、1、2、4、7 均走到 `0x6DFB7`。这解释了间歇性错误为何可能持续到拔插。黑屏起点属于手机输出、线盒转发还是眼镜收流，仍须用故障当下的 DP/AUX 与错误状态区分。 [眼镜系统处理真实断开的路径](cv10-original-cable-handoff-20261126/headset-pd-analysis.md#头显处理断开与复位的路径)

**PCUI 关屏可以触发更深的复位。** 原厂 `AT^SWITCHSCREEN=0` 先写入关屏请求并返回 `OK`。显示任务仍在运行并处理该请求时，`0x6DEC1` 在已配置的 DP 会话构造 HPD low 的 PD Attention `FF018106 0000001A`，并经 `0x6DECB` 进入眼镜内部 DP/LCD 桥复位。离线回放记录到桥复位 GPIO `0x102` 从低到高。再发 `AT^SWITCHSCREEN=1` 后，任务进入桥初始化。回放显式调用了桥的就绪回调，观察到 HPD high 报文 `FF018106 0000009A`。真实硬件能否产生该回调仍待实测。如果在显示任务处理之前已发出开屏，两次命令都可能返回 `OK` 并跳过 HPD 和桥复位。11 月 26 日实机的 0/1 循环两次都收到应答，镜片仍黑，该轮没有同步 HPD 记录。普通 Android USB Host 可在授予 CV10 访问权限后发送 PCUI 命令。 [固件回放输出](../research/evidence/cv10-357-switchscreen-replay-20261204.json) · [历史实机对照](../research/evidence/fold7-original-2a-reattach-20261126.json) · [Android 无 root PCUI 实测](usb-panel-research.md)

在已检查的 .357 PCUI 命令与 HID 控制中，没有确认可安全重启整副眼镜的通用入口。物理移除走独立的系统路径，在特定条件下可重启眼镜主控。 [眼镜系统与复位路径](cv10-original-cable-handoff-20261126/headset-pd-analysis.md#头显处理断开与复位的路径)

## 把链路重训练和眼镜重置分开验证

用不断变化的测试卡，固定佩戴状态、亮度、接线及供电。每次故障先保留坏状态，拍镜片并留下系统外显截图、事件和设备时钟。每个对照动作分别在独立复现中做，避免前一个动作已经改变坏状态。

| 对照动作 | 证明动作实际发生 | 镜片恢复时的结论 |
| --- | --- | --- |
| 通过 PCUI 复位眼镜显示桥 | 关屏后捕获 HPD low，再开屏并捕获 HPD high、训练和重新出流，同时检查 IMU 设备时钟 | 若设备时钟连续，显示桥复位加 DP 重训已足以恢复本次故障 |
| 只重训练 DP，保持头显供电 | 保持头显侧 VBUS 和设备时钟连续，记录 HPD IRQ 和 AUX 上的训练图样写入 DPCD `0x102`，并读回 `0x202–0x204` | 视频链路重建足以恢复本次故障 |
| 退出并重新进入 DP Alt Mode，保持头显供电 | 记录 CC 上 `FF01` 的 Exit、Enter/Configure、HPD，核对设备时钟是否连续 | 若单独重训失败而此组恢复，优先修正完整 Alt Mode 重协商或线盒转发 |
| 只断开并恢复眼镜端 | 记录镜片复显、USB 与外显重新枚举、设备时钟，同时对照头显侧 VBUS | 若其余对照确已执行且均失败，优先查眼镜 DP 接收、MIPI/面板和冷初始化 |

暂无 CC/AUX 分析仪时，原厂线有辅助供电可先对比只重插手机端和只重插眼镜端。开着辅助 5 V 仍需读回眼镜设备时钟，确认手机端重插是否也重置了眼镜。原厂线和全功能 C-C 直连的 A/B 应保持 Fold7 为三星镜像模式，实际外显时序一致。直连也曾见到系统只给出 640×480 的独立情况，应在恢复原生时序后再比较。 [实测连接方式与活动时序](device-openxr-check.md#同一接线切换三星扩展和镜像) · [DP 训练取证方法](https://www.ti.com/lit/an/sdaa295/sdaa295.pdf) · [USB-C Alt Mode 驱动接口](https://www.kernel.org/doc/html/latest/driver-api/usb/typec_bus.html)

## 解决路径

- **Monado CV10 rc.14 实验入口。** 「设置 → 实验室 → 尝试恢复 CV10 黑屏」要求 Android 仍识别到 CV10 外显、眼镜 USB 在位并授权。应用独占 PCUI，在关屏应答后等待原外显移除，窗口最长 2.5 秒，再补发开屏。它报告 Android 是否重新枚举外显，镜片出画仍需观察。原有 Shizuku 电源复位作为独立对照留在同一页。发布版通过主机用例，真实黑屏现场回归待做。
- **已实测恢复。** 保持 Fold7 端和辅助供电，重接眼镜端约 5 秒。按需重新授权 USB，以镜片里的活动测试图验收。
- **优先实测无 root 的 PCUI 恢复。** 同一个 Android USB Host 客户端独占 PCUI，暂停自动开屏重试，发 `SWITCHSCREEN=0` 后等待物理外显移除或可观测的 HPD low，再发 `SWITCHSCREEN=1`。等待有上限，超时仍补发开屏请求。验收同时要有 HPD high、DP 训练和镜片出画，尽可能核对 IMU 时钟连续。若 Android 无法观察 HPD，先用 bugreport 或 CC/AUX 记录验证原厂线和直连上的显示事件，再决定怎样在 UI 上确认执行状态。
- **按实测结果修复固件。** 若复训足以恢复，优先从眼镜或线盒发出真实 HPD 事件。若须完整重协商，验证能控制眼镜端 Type-C 断开与重连的线盒方案。若只有冷启动恢复，优先修正 .357 恢复分派，保留首个错误，按证据恢复本地 FIFO/MIPI 或面板，检查状态后清除原因。对持续错误限制重试次数并设冷却，避免循环闪黑。先离线回放，再用可回刷设备验证佩戴、休眠、稳定输入和持续失锁。
