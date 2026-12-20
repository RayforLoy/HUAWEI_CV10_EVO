# HUAWEI CV10 EVO

项目目标是在 Galaxy Z Fold7 上运行标准 OpenXR 应用，由 HUAWEI VR Glass CV10 显示独立双目画面并提供头部 3DoF。Fold7 上未经修改的 Khronos `hello_xr` 已通过双眼镜片实拍、立体视差和眼镜姿态验证。当前使用定制运行时 **Monado CV10**。

[Monado CV10 整合预发布 v0.1.4-rc.18](https://github.com/RayforLoy/Monado_CV10/releases/tag/v0.1.4-rc.18) · [稳定版 v0.1.3](https://github.com/RayforLoy/Monado_CV10/releases/tag/v0.1.3) · [Windows 连接线工具（主项目 v0.1.1）](https://github.com/RayforLoy/HUAWEI_CV10_EVO/releases/tag/v0.1.1) · [跨电脑接手指南](AGENTS.md)

## Android 源码与安装包

| 项目 | 源码及构建 | 安装包 |
| --- | --- | --- |
| Monado CV10 运行时 | [当前源码及构建说明](https://github.com/RayforLoy/Monado_CV10/blob/main/README.md)，本地位于 `ports/Monado_CV10` | [整合预发布 ARM APK](https://github.com/RayforLoy/Monado_CV10/releases/tag/v0.1.4-rc.18)，在 Broker 选择 **Monado CV10**（`org.cv10.monado.out_of_process.launcher_preview`） |
| PiliPlus Monado 播放器 | [源码与移植提交](https://github.com/RayforLoy/piliplus_monado)，本地位于 `ports/piliplus_monado` | 在子模块内运行 `python build.py`，产物为 `dist/PiliPlus-CV10.apk` |
| Pocket XR CV10 | [Build and display integration](https://github.com/RayforLoy/pocket-xr-cv10/blob/codex/cv10-optics/docs/CV10.md)，本地位于 `ports/pocket-xr-cv10` | 在子模块内构建 `org.cv10.pocketxr` |
| Moonlight XR CV10 串流客户端 | [源码补丁、构建及实机记录](ports/moonlight-xr/README.md)，当前源码位于 `D:\moonlight-android-xr` 工作树 | 构建 `nonRootRelease` 的 arm64-v8a APK。正常退出及重进已使用带卸载修复的 Monado 预览包验证。2026-12-13 的本地构建包内含当前源码的 signed release（SBS/TAB、180/360、鱼眼投影） |
| Wolvic CV10 浏览器 | 本地位于 `ports/Wolvic_CV10`（分支 `cv10/upstream-main`，HEAD `cca8e3989`，含 `currentPhoneHand()` / `switchPhone()` AIDL 修复） | 本地构建包内的 aospArm64GeckoGeneric signed release（versionCode 203540149），签名 `CN=CV10 Local Release`，覆盖安装需同签名 |
| vr-media-player | 本地工程位于 `.research/vr-media-player`（Godot 4.3 + GoZen/MediaCodec 硬件解码） | 本地构建包内的 APK33。支持 Mono/Full/Half SBS、Full/Half TAB 及文件名自动识别，需要存储访问权限 |

2026-12-20 的本地发布包为 `.research/release-cv10-apps/cv10-apps-20261220-rc18.zip`（SHA-256 `49ea5b15edf423cddce7f5d9dd052f2ef1601aca20de92450481e0de0a796d09`，322,122,032 字节），内含当前构建的 Monado CV10 预览运行时（rc.18）、上一版 rc.17 运行时、Wolvic、Moonlight XR、vr-media-player、hello_xr 样例与 Khronos Runtime Broker 十个 APK、带截图与安装/使用教程的使用说明 PDF、`SHA256SUMS.txt` 与安装说明。rc.18 补上了 3D Home 缺失的 CF20 模型：此前正式构建从未把控制器模型传给 CMake，运行时拿不到 CF20 资产，服务端在枚举阶段把该渲染模型静默剔除，3D Home 因此只画得出手机模型；现在随包分发握持点对齐的 CF20 模型与 6DoF 套件的左右握持坐标模型，`scripts/build-cv10-apks.ps1` 默认把它们内嵌进构建产物，用户不再需要手动导入 GLB 文件（需要不含模型的构建时给脚本加 `-NoEmbeddedModels`），原生 OpenXR 版本串随标签更新为 v0.1.4-rc.18，6DoF 光学融合路径未改动。此前版本还包含 CF20 初始位姿朝前（第一次给出可用姿态即读取当前头显朝向作为基准，射线初始指向用户正在看的方向，与 3D Home 锚定当前头部朝向一致，保存过的校准偏航只在头显姿态未到达时兜底）、3D Home 射线由 2 mm 加粗到 4 mm 与光斑直径放大两倍、手机模拟手柄换手时 CF20 不跟随的问题修复、首页 6DoF Kit 授权按钮、6DoF 套件页第三项纯 3DoF（头部 USB-IMU 3DoF + 双手柄 IMU/按键，无 SLAM）、长按 Home 回正朝向重取、3D Home 图标状态栏，并从长按菜单移除「使用6DoF追踪」按钮；Wolvic 更新到含手机手状态 AIDL 修复的构建。三个客户端均已补齐 Android 11+ 的 `<queries>` 包可见性声明（Broker 与两个运行时包名），可在普通安卓设备上直接发现运行时。`.research` 是本机工作目录、不随 Git 提交；换机时按上表各行源码重建，或从该压缩包中取出 APK 后核对 SHA-256。手柄选择、6DoF 套件、3D Home 状态栏与手机面板的完整操作说明见 [CV10 手柄、6DoF 套件与 3D Home 状态栏使用说明](docs/cv10-controller-usage-20261220.md)，手柄渲染模型的来源与核对方法见 [CV10 手柄渲染模型资产来源](docs/cv10-controller-models.md)。

新电脑运行以下命令，获取主项目及对应版本的子模块。

```shell
git clone --branch codex/cv10-phase1 https://github.com/RayforLoy/HUAWEI_CV10_EVO.git
```

进入仓库后运行 `git submodule update --init --recursive`。仅检出源码时，可在运行前为当前终端设置 `GIT_LFS_SKIP_SMUDGE=1`，跳过 Pocket XR 的历史 Play 发布附件。

当前固定的 Monado 子模块已合入华为原厂 CV10 双眼投影、RGB 畸变和光心偏移，并包含 Pocket XR 宽视场选项。Fold7 的早期构建已验证软件瞳距会改变 OpenXR 返回的左右眼位间距。包含这些更新的 v0.1.4-rc.2 预发布包待实机验收。[光学与瞳距实测](https://github.com/RayforLoy/Monado_CV10/blob/main/history/fold7-oem-optics.md)

[整合版实测与原厂实现对照计划](docs/cv10-unified-runtime.md) · [2026-11-27 夜间维护交接](docs/cv10-maintenance-20261127.md)

当前源码的原厂交互适配、中心超分辨率和增强渲染设置见以下文档。[Monado CV10 使用说明](https://github.com/RayforLoy/Monado_CV10/blob/main/README.md) · [原厂渲染对照](docs/cv10-oem-rendering.md) · [原厂手机与 CF20 切换](controller/oem-controller-switching.md) · [Fold7 已知问题](docs/fold7-openxr-known-issues.md)

## 各会话进度 · 2026-11-26

| 会话 | 已验证 | 待验证或待取得的材料 |
| --- | --- | --- |
| 核对资源并移植OpenXR | 在 Fold7 上，Monado CV10 经 USB 开屏、从眼镜 IMU 以约 1 kHz 采样，官方 `hello_xr` 进入 FOCUSED。两台摄像头分别拍到正读的 L↑、R↑ 和样例方块，双眼水平视差方向正确。[构建及证据](https://github.com/RayforLoy/Monado_CV10/blob/v0.1.2/README.md) | 当前提供旋转 3DoF。镜片畸变、个体瞳距与三轴角度精度待标定；Android XR 通用启动器兼容性尚未验证。 |
| 核对资源并移植OpenXR · 桌面与时序 | Globalka 已把手机桌面和 Windows 桌面投到镜片，接入眼镜姿态。Monado 的 MAILBOX 配合会话刷新率脚本，使外屏图层从约 60 升至 90 次呈现/秒，画面就绪到呈现中位等待从 27.5 降至 10.3 ms，佩戴者确认转头拖影明显减少。[Globalka 移植](ports/globalka/README.md) · [Windows 发送端](docs/windows-desktop-sender.md) · [时序实测](research/evidence/fold7-cv10-frame-pacing.json) | v0.1.0 使用 ADB 会话脚本。[v0.1.1 Shizuku 版](https://github.com/RayforLoy/Monado_CV10/blob/v0.1.2/history/shizuku-120.md) 已验证在手机上启动和恢复；完整运动到成像延迟仍待测量。 |
| 移植 PiliPlus VR 播放器 | 11.19 版已在 Fold7 从推荐页选片播放，mpv 切换到 VR SurfaceTexture，OpenXR 会话进入 FOCUSED。1920×1080 视频交换链在两个三秒窗口分别收到 90、91 帧。[移植与构建](https://github.com/RayforLoy/piliplus_monado/blob/de31798f68501b75c96977e9f64dbaf61944119a/README.md) · [可复用移植流程](.agents/skills/cv10-openxr-port/SKILL.md) | 该轮仅验证手机端播放；仍需用 Monado CV10 对播放器本身做双眼镜片实拍和转头测试。 |
| 核对资源并移植OpenXR · 原厂手机线 | 在接外部 5 V / 2 A、装有 2 A 测试固件的原厂线上，Fold7 独立启动了原版 `hello_xr`。运行时重新取得眼镜 HID 后会再检查来源、发送开屏。先接线再开应用拍到右眼蓝块，用户随后两次复测通过。[实机记录](docs/device-openxr-check.md#原厂线重接时的黑屏) | 已观察到开屏应答 OK 而镜片仍黑的状态。实测保留手机端和供电、只重插眼镜端可恢复；触发条件仍待定位。 |
| 研究固件升级工具 | 原厂 C9.52.6 和 C9.49.6 已做过对照，回刷后双读的 49,152 字节与备份一致。Windows 工具可读电量计原值。[头显升级器](docs/firmware-resource-analysis.md) · [连接线协议](docs/cable-firmware-research.md) · [工具与操作记录](docs/cable.md) | 两个原厂镜像在早期 Fold7 对照中均黑屏；后续 2 A 测试配置的结果见下表。电池健康状况仍待实测。[早期对照与镜片实拍](docs/cv10-original-cable-overnight-20261126.md) |
| 调研 VRglass 点亮开源项目 | 比较了七个项目或构建分支，整理了 Globalka 在三星设备上的出图记录、Flip5 的 IMU 实验和 Jetson 的显示异常。Fold7 本地复测确认同一条普通 C-C 线在 DeX 扩展与镜像模式下表现不同。[开源项目调研与原始出处](docs/vrglass-open-source-survey.md) | B 站所述闪烁评论的原文尚未定位。 |

## 硬件实测 · 更新于 2026-11-26

| 主机与线材 | 镜片观察 | 已确认的系统行为 |
| --- | --- | --- |
| P40 Pro+，普通 C-C | 用户实测可见 | 作为同一副眼镜、同一根线的对照 |
| Windows，普通 C-C | 用户实测 SteamVR 可见 | 本机安装 HiSuite 和 NOLO HOME |
| P40 Pro+，原厂手机线 | 早期测试黑屏；同一根线装入 2 A 测试固件并外接 5 V 后，华为 VR 可见 | P40 使用 3200×1600、70 Hz。[右眼实拍](research/evidence/p40-original-2a-vr-right-20261126.jpg) |
| Fold7，原厂手机线，2 A 测试固件，外接 5 V / 2 A | 原版 `hello_xr` 右眼蓝块可见 | 读取眼镜 IMU。面板 3200×1600、90 Hz，图层实测 89.96 次/秒。[先接线后启动实拍](research/evidence/fold7-original-2a-delayed-start-right-20261126.jpg) |
| Windows，RTX 3070 Laptop，以上原厂线及供电 | 右镜片拍到 SteamVR 菜单，转动眼镜后测得约 14° 姿态变化 | NOLO HOME 连接后使用 NVIDIA 直连 90 Hz。个别会话控制接口掉线，需重插眼镜端。[实测与恢复步骤](docs/device-openxr-check.md#windows-原厂手机线与-nolo-steamvr) |
| Fold7，普通 C-C，三星 DeX 扩展 | 镜片黑屏，摄像头复测一致 | HUAWEIAV03 为 640×480 @ 60 Hz，PCUI 开屏返回 OK |
| Fold7，同一接法，三星「已镜像」 | 左右镜片均拍到正向测试图和官方 hello_xr 方块 | Monado CV10 向 HUAWEIAV03 提交双目画面，使用眼镜 USB IMU；面板活动模式 3200×1600 @ 90 Hz |

**Fold7 启动方法**　在三星 DeX 外接显示器设置选择「已镜像」，在 Khronos OpenXR Runtime Broker 选择 **Monado CV10**。普通 C-C 线可直接接眼镜。使用上表的原厂手机线时，先给线盒接入 5 V，再接已解锁的 Fold7。戴上眼镜，从手机桌面打开 `hello_xr`，系统询问时允许 Monado CV10 访问 HUAWEI GLASS HID。需要手机独立高刷时，启动 Shizuku 并在 Monado CV10 中启用独立 120 Hz。[接线、权限与刷新率验收](AGENTS.md#设备与验收)

## 研究与工具

- [原厂线固件逆向与诊断](docs/cable-firmware-research.md) 对照 C9.49.6 镜像与实机 USB 应答，记录显示与供电功能、配置常量和诊断上位机的使用方法。

- [USB 开屏研究](docs/usb-panel-research.md) 对照公开项目、原厂服务及本机识别出的 PCUI 端点。
- [Fold7 与 P40 真机记录](docs/device-openxr-check.md) 包含无线 ADB、设备版本、当前显示模式和 OpenXR 验证。
- [PC 升级器与眼镜固件](docs/firmware-resource-analysis.md) 给出两份镜像的版本、目标、校验和升级日志。
- [原厂线实测与使用方法](docs/cable.md)和[连接线工具](tools/cable.py) 用于区分线缆控制器与头显，核对固件。运行 `python tools/cable.py --help` 查看命令。
- [Android 显示测试程序](probe/Probe.java) 用系统 Presentation 接口向外屏提交左右眼测试图。Windows 构建命令为 `python probe/build.py`，输出在 `.research/probe/cv10-display.apk`。同一程序可经 USB 读取 CV10 型号、发送开屏命令及短时采集头显 HID 报告。需要 JDK、Android SDK Platform 36 和 Build-Tools 36.0.0。用 `adb -s <设备> install -r .research/probe/cv10-display.apk` 安装。解锁手机并打开「CV10 显示测试」，按屏幕名选择目标。通过 ADB 启动时可用 `adb -s <设备> shell am start --display 0 -n org.cv10.displayprobe/.Probe --ez auto_cv10 true` 在已识别的 HUAWEIAV03 上自动显示。
- [Fold7 点亮手册](docs/fold7-bringup.md)、[原厂 APK 分析](docs/apk-research.md)及[样本清单](research/sources.json)保留复测步骤和前期证据。

## 资料归档与发布规则

| 资料 | 存放及获取方式 |
| --- | --- |
| 固件与烧录工具 | 线盒原版和测试镜像归入 `firmware_update/firmware/`。Windows、Android 烧录工具放在 `firmware_update/tools/`，厂商头显升级套件保留在 `firmware_update/official/`。按型号、CRC 和 SHA-256 选择文件。[固件与升级工具](docs/firmware-update.md) |
| 文档和参考资料 | 指南、研究报告放在 `docs/`。PDF、Office 文档与升级日志放在 `docs/reference/`，保留原文件名。升级程序自带的许可和运行文件随套件保存。 |
| Android 参考安装包 | 从设备提取的应用及群共享的独立 APK 作为 GitHub Release 附件。提取包命名为 `<原文件名去掉扩展名>_extracted.apk`，先按原文件字节计算 MD5 去重，再以 SHA-256 核对下载结果。群共享包保留普通 `.apk` 后缀。项目自建的 Android 烧录工具归固件目录。[APK 下载与校验清单](docs/apk-archive.md) |
| 其他工具和附件 | 桌面发送端和定制 Globalka 客户端放在 `tools/globalka/`，外设助手、手柄模型及配套程序放在 `tools/accessories/`。 |

`resources/` 仅作临时收件目录，整理完保持为空，整个目录由 Git 忽略。新资料按上表归档后再更新链接、构建脚本和校验清单。原始本机快照和未分发的厂商样本保留在本地。项目原创代码与第三方附件各自沿用其许可。
