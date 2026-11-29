# Fold7 / Monado CV10 rc.9 交接

2026-11-29，香港时间。主项目 `main` 的 Monado CV10 子模块固定到 `0f2ac0d0cecf8dfddef0fbcff6dfcda79ffd6a69`，与 `v0.1.4-rc.9` 标签一致。发布包的 ABI 为 `arm64-v8a`，包名为 `org.cv10.monado.out_of_process.launcher_preview`，版本代码为 112。[rc.9 预发布和校验附件](https://github.com/RayforLoy/Monado_CV10/releases/tag/v0.1.4-rc.9)

公开 APK `Monado-CV10-0.1.4-rc.9-arm64-v8a.apk` 的 SHA-256 为 `38bf6292272d3587ab2dd45266b1190f0faa3da3d54ffb230cdb3802d0af291b`。证书 SHA-256 为 `68365fa0904432aaa86a8904c691f9e6487414dc959786d72831a083b9f23fca`，可覆盖同签名的旧预览包。APK 通过 16 KiB ZIP 对齐检查。发布页的 Khronos Broker 和 Windows 游戏手柄接收端沿用已校验的 rc.8 附件。

## 上手和复现

1. 更新干净的主项目 `main` 后运行 `git submodule update --init --recursive`。用 `git -C ports/Monado_CV10 rev-parse 'v0.1.4-rc.9^{commit}'` 核对标签和子模块。
2. Fold7 使用已验证的原厂线和外接 5 V / 2 A，先接辅助供电，再接手机。三星外接显示选择「已镜像」。设备首页核对 USB 授权和协商输出，在 Broker 选择 Monado CV10 预览包。
3. 首页「通过 Shizuku 一键授权」可启用音量键服务、悬浮窗和持续高刷。若 Shizuku 未运行，会打开其管理器。持续高刷成功后，日常使用可在停止 Shizuku 时继续保持，需要恢复时从首页操作。配对、系统授权和刷新率恢复记录由各台设备管理。
4. 长按手机手柄的「菜单」可切换 Xbox 或普通手机手柄、开始和停止录屏。也可在设备首页点「录制头显」。录像保存为 `Movies/Monado CV10` 中的 1600×800 双目无声 MP4。CF20 与手机的激光俯仰角位于「设置 → 手柄与输入 → 手柄激光角度」。

新装默认值来自 Fold7 的实测配置。虚拟瞳距 71 mm、每眼 2240×2240、开启中心锐化、眼镜亮度 4 档、Pocket XR 预览开启宽画布。覆盖安装继续使用用户已保存的偏好。

## Fold7 实测

用上面 SHA-256 对应的 APK 覆盖安装后，从原版 Khronos OpenGLES `hello_xr` 冷启动。样例创建两个 2240×2240 交换链并进入 FOCUSED。原厂线上 CV10 协商输出为 3200×1600、90 Hz，手机主屏为 120 Hz，驱动回读亮度 4 档并持续收到眼镜 IMU。左镜片拍到蓝色方块。首轮呈现采样有一次约 257 ms 的时间戳空档。静态场景复采使用 22 个相互重叠的窗口，取得 1107 次实际呈现，平均 89.98 帧/秒。[左镜实拍](../research/evidence/fold7-monado-rc9-left-20261129.jpg) · [实测数据](../research/evidence/fold7-monado-rc9-20261129.json)

同一 `hello_xr` 进程内，普通手机手柄为 1080×2520 竖屏，Xbox 为 2520×1080 横屏，再切回竖屏。手机菜单完成了横跨两次方向切换的录屏，生成 306 帧、约 30.39 帧/秒的双目视频，切换前、中、后的两眼都解码出样例方块。

实测源提交 `54502159d582f4ea655c8474b7fccc0df2792851` 中的本地资源版也验证了手机菜单离线录屏、系统方向切换和九项定位资源的手机内离线回放。配合定位器和标定的实时 6DoF 追踪仍待验收。

## 模型和定位资源

公开 APK 内置项目生成的手机模型，并支持导入已校准的 CF20 模型。两只原厂 6DoF 手柄 GLB 和华为定位 SDK 通过 Monado 的本地构建参数加入。换机时可在本地准备 `cv10ControllerModel`、`cv10KitControllerModelDir` 和 `cv10KitSdkAssets` 对应的输入，继续复现已经验证过的资源配置。[构建参数与目录清单](https://github.com/RayforLoy/Monado_CV10/blob/v0.1.4-rc.9/README.md) · [定位套件校准流程](../controller/README.md)
