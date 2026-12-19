# CV10 手柄追踪问题交接（2026-12-19）

> 本文件为较早基线，问题已由官方 PostureFusion 重写轮解决；最新交接见 [handoff-cv10-hand-tracking-2026-12-19-official-fusion.md](handoff-cv10-hand-tracking-2026-12-19-official-fusion.md)。

## 当前任务与优先级

继续修复 X4000 上 Huawei HandSDK 手柄 6DoF：手柄快速移动或离开定位器视野后仍会丢失，画面位置闪移、回归延迟，且用户最新反馈仍有原地转。当前只能说追踪链路在手柄可见、静止时能短暂连续输出；**追踪问题没有修好，也没有通过验收**。

优先抓取快速移出/移回视野失败瞬间的双柄位置、姿态、HandSDK state、PositionFilter 转换和 IMU 日志，再按观测修正。XR Home 做 1 秒与 3–5 秒短测，之后复查 Wolvic。设备已无线连接，可直接继续实测。

## 校准保护约束

用户明确要求保留目前的位置、朝向校准。后续只改采样时序、有效性判定、丢锁状态机、预测和过渡；不要改控制器校准四元数、坐标轴映射、圆环安装方向、手柄模型朝向、射线方向或模型偏移。每次改动前对照现有工作树，保护其他会话的修改。

## 当前基线和工作树

- 主仓库：`F:/HUAWEI_CV10_EVO`，分支 `codex/cv10-phase1`，HEAD `52ddf0657b100e30b22ad6e3d35139d196e518b6`。
- 子模块：`ports/Monado_CV10`，分支 `cv10/rc9-local`，HEAD `f125fbd347728635fd6e5e7ca585608f04b6ec42`。
- 主仓库与子模块工作树都很脏，包含其他会话和 Antigravity 的改动。本轮没有提交；**不要 reset、checkout、清理或覆盖其他工作**。主仓库和子模块的当前改动已混在一起，单靠 `git status` 不能区分所有权。

## 当前设备和安装包

- X4000 无线 ADB：`192.168.0.155:5555`，产品 `X4000_PRC`，当前 XR Home Activity 为 `Cv10SpatialLauncherActivity`。
- 包名：`org.cv10.monado.out_of_process.launcher_preview`，版本 `0.1.4-rc.14`，versionCode `117`，arm64 Debug / OutOfProcess。
- APK：`ports/Monado_CV10/src/xrt/targets/openxr_android/build/outputs/apk/outOfProcess/debug/openxr_android-outOfProcess-debug.apk`
- 当前 APK SHA-256：`5290D984B6B7C98673AA91D3146ED0CF9DD9E1E6E33BADC172BC2EDF4A1E6B22`
- 最近 Gradle 构建成功，APK 已通过无线 ADB 覆盖安装并进入 XR Home。`git diff --check` 通过；仅有既存 CRLF 转换提示。

构建参数沿用本机配置：Java 21、Android SDK、本机 SNPE `C:/Qualcomm/AIStack/SNPE/2.17.0.231124`、仓库 `.research/kit-sdk-assets`、子模块 `.research/cv10-kit-models`。安装命令：

```powershell
cd F:\HUAWEI_CV10_EVO\ports\Monado_CV10
$env:JAVA_HOME='C:\Program Files\Java\jdk-21'
$env:ANDROID_HOME='C:\Users\zjuli\AppData\Local\Android\Sdk'
$env:GRADLE_USER_HOME='C:\Users\zjuli\.gradle'
$env:HOST_OS='windows'
.\gradlew.bat --console=plain -Pcv10Abi=arm64-v8a -Pcv10LauncherPreview=true -Pcv10KitSdkAssets=F:/HUAWEI_CV10_EVO/.research/kit-sdk-assets -Pcv10KitControllerModelDir=F:/HUAWEI_CV10_EVO/ports/Monado_CV10/.research/cv10-kit-models -Pcv10SnpeSdk=C:/Qualcomm/AIStack/SNPE/2.17.0.231124 -PpythonBinary=C:/Users/zjuli/AppData/Roaming/uv/python/cpython-3.14-windows-x86_64-none/python.exe :src:xrt:targets:openxr_android:packageOutOfProcessDebug
adb -s 192.168.0.155:5555 install -r F:/HUAWEI_CV10_EVO/ports/Monado_CV10/src/xrt/targets/openxr_android/build/outputs/apk/outOfProcess/debug/openxr_android-outOfProcess-debug.apk
```

## 本轮代码变化

主要文件：

- `ports/Monado_CV10/src/xrt/targets/openxr_android/src/main/java/org/freedesktop/monado/openxr_runtime/Cv10KitTrackingService.java`
- `ports/Monado_CV10/src/xrt/targets/openxr_android/src/main/java/org/freedesktop/monado/openxr_runtime/PostureFusion.java`
- `ports/Monado_CV10/src/xrt/drivers/android/cv10_controller.c`
- `ports/Monado_CV10/src/xrt/targets/openxr_android/src/main/cpp/cv10_launcher_pointer.hpp`
- `ports/Monado_CV10/src/xrt/targets/openxr_android/src/main/cpp/cv10_spatial_launcher.cpp`
- `ports/Monado_CV10/src/xrt/targets/openxr_android/src/main/java/org/freedesktop/monado/openxr_runtime/Cv10SpatialLauncherActivity.kt`

追踪调整：

- 左右手柄独立维护 `tracked / reacquiring / blending / held` 状态；三帧确认按新双目帧序号去重，避免高频姿态查询把同一图像误数成多帧。
- 位置锁租期从 250 ms 调为 700 ms，重捕获确认窗口为 1.2 s，三帧位置聚拢范围从 10 cm 调为 18 cm，确认后 120 ms 从保留位置过渡到融合位置。
- `PostureFusion` 不再因单次 HandSDK state 1 预测查询立即进入 lost；700 ms 没有 state 2 才转失锁。大角度重新锚定仍要求独立新光学帧确认。
- 静止检测放宽陀螺与加速度门限并使用滞回，试图抵消 IMU 零偏造成的原地转。用户最新反馈仍有原地转，说明该修复没有通过；需检查失败时 `Cv10KitFusion still/gyro/q3/out`，不要假定此项已解决。
- 失锁时保留最后可信位置，位置有效但清除 tracked 标志；恢复后再置回。

显示调整：射线总宽 2 mm；命中光斑尺寸放大到此前的 1.5 倍，圆环描边减细并保留柔边光晕。方向、模型和校准未改。

## 实测和设备证据

测试顺序中，用户曾在一版中间包反馈“原地转暂时消失，但快速移动仍丢失、闪移和延迟”；随后明确更正当前**仍会原地转**。以最新反馈为准：三个追踪症状都仍需解决。

最新 APK 在手柄位于视野且相对稳定时，logcat 曾连续读到双侧 `state=2`、`position=tracked`；样本间隔约 38–64 ms，双目约 15 Hz，HandSDK 双目输入约 45 Hz，姿态查询约 160–171 Hz。这仅证明可见时的数据链在运行，不能证明离开视野后的回归通过。

启动后另一次诊断窗口出现双侧 `state=255`、HandSDK 位姿结果为 0、HID 仍在线。对应 16:25 保存的 HTP 输入图中没有明显亮起的控制器灯环，因此该窗口不能用于判断模型在灯环可见时是否漏检。输入图仅是当时启动样本，不代表现在的视野。文件在 `.research/device-diagnostics/2026-12-19/`，为本地忽略诊断数据。

历史同一 logcat 观察到零星合成器漏帧约 6–8 ms；HTP 平均耗时约 4–5 ms。现有证据不足以把用户所说的持续丢失、闪移和原地转归咎于算力或合成器掉帧。需要在用户报告失败的准确时间窗口同时核对状态与帧时间。

## 建议下一步

1. 先确认用户已戴上 CV10、双柄已唤醒且灯环处于定位器视野；从 XR Home 复现一次快速移出/移回，左右分开测，按秒记录。
   - 若停在手机端 Monado 页面，点底栏「应用」，滚动到页面下方并点「打开 3D 启动器」进入 XR Home。覆盖安装会把 Activity 退回 Android 启动器，需要重新打开。
2. 失败时立刻抓约 10 秒日志，保留系统时间戳：

   ```powershell
   adb -s 192.168.0.155:5555 logcat -v threadtime -d -t 2500 |
     Select-String 'Cv10TrackingPerf|Cv10KitInputProbe|Cv10HandSdkProbe|Cv10KitFusion|Cv10KitSlamProbe|Cv10RecenterProbe|Cv10SnpeHiai|probably missed frame|GC\('
   ```

3. 重点辨别：`state=1/255` 时位置滤波是否变 `held/reacquire`；重捕获序号、候选位置 spread、拒绝原因和 blend 持续时间；静置时 `still` 是否持续为 true，以及 q3/out 是否继续转；另一只手是否同时受影响。
4. 当前日志没有记录足够的逐次重捕获残差。需要时添加低频事件日志：失锁、首帧候选、候选帧数/spread、拒绝原因、开始 blend、结束 blend；避免每帧刷日志。
5. 不要继续盲目放宽门限。18 cm / 120 ms 的最新参数必须先做用户秒级回归测试；若仍闪移，依据失败日志检查 HandSDK state2 跳位、state1 预测位置和滤波拒绝路径。
6. XR Home 稳定后，再在同一包中用 Wolvic 复查。P40 原厂对照可留到有具体日志疑点时再接入。

