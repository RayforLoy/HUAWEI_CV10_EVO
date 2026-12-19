# CV10 手柄 6DoF 追踪交接（2026-12-19 晚 · 官方 PostureFusion 重写轮）

本文取代同日较早的 [handoff-cv10-hand-tracking-2026-12-19.md](handoff-cv10-hand-tracking-2026-12-19.md)（旧基线、旧问题已过时）。本轮只改追踪算法，坐标变换、手柄模型矫正、校准四元数、坐标轴映射、圆环安装方向、手柄模型朝向、射线方向和模型偏移均未触碰。

## 本轮结论

按官方 `PostureFusion::Fusion` 状态机与增益重写手柄姿态融合后，test13（245.6 s，双柄静止 / 快速挥动 / 移出移回视野）通过：

- 双柄全程 `opt=true`、`pos=tracked`；L 7 对、R 7 对 `optical-loss/relock`（间隔均 4–6 ms），**0 次 reject、0 次 reanchor**，无丢追、无原地打转。
- 静止输出平滑：outQ 每 250 ms 步进 L p50 0.66° / p90 1.35° / max 1.84°，R p50 0.59° / p90 1.24° / max 2.44°。静止中 HandSDK `rawQ` 的 14.5° / 14.1° / 6.7° / 7.4° 跳点被完全抑制（outStep 仅 1.0° / 0.7° / 0.0° / 0.1°）。
- 运动跟踪：outQ 与 rawQ 误差 L p50 0.17° / p90 1.40° / p99 3.20° / max 8.16°，R p50 0.29° / p90 1.36° / p99 3.74° / max 6.95°；最大值出现在 13.6 rad/s 极快挥动重锁瞬间，约 0.25 s 内收敛到 1.6–1.9°。
- 当前本地安装 APK SHA-256：`EAF443AAE652F1EFAF4BB948E06A9C8E29DF6AEBE6EAE0B91868BFE81E1C6568`。**未提交、未推送、未打标签、未发布。**

## 硬约束

- 用户明确要求：**只改追踪算法**（采样时序、有效性判定、丢锁状态机、预测与过渡）；不得改当前部署的坐标变换、手柄模型矫正、校准四元数、坐标轴映射、圆环安装方向、手柄模型朝向、射线方向、模型偏移。涉及 `Cv10KitReport.java`、`cv10_controller.c` 的坐标/模型代码不要动。
- 参考官方 APK：`F:\vr-sdks\HuaweiVR\Official APKs`。官方 `PostureFusion::Fusion` 证据在 `.research/hvrsdk-libs/pf_disasm.txt`、`official_pf_pdc.txt`、`official_ctrl_pdc.txt`。
- 主仓库和子模块工作树都很脏（含其他会话 / Antigravity 改动）；**不要 reset、checkout、clean、stash 或覆盖**。不要提交、推送、打标签，除非用户明确要求。
- 含中文的文件只用 UTF-8 文件读写工具编辑；PowerShell 只用于 ASCII 命令、构建和 ADB。

## 仓库与工作树

- 主仓库：`F:/HUAWEI_CV10_EVO`，分支 `codex/cv10-phase1`，HEAD `52ddf0657b100e30b22ad6e3d35139d196e518b6`（本地工作树有未提交改动）。
- 子模块：`ports/Monado_CV10`，分支 `cv10/rc9-local`，HEAD `f125fbd347728635fd6e5e7ca585608f04b6ec42`。
- 本轮涉及文件（子模块内）：
  - `src/xrt/targets/openxr_android/src/main/java/org/freedesktop/monado/openxr_runtime/PostureFusion.java`：未跟踪文件（`??`），本轮整体重写。
  - `src/xrt/targets/openxr_android/src/main/java/org/freedesktop/monado/openxr_runtime/Cv10KitTrackingService.java`：已修改（`M`）；该文件含此前会话大量未提交改动，本轮只改 `readHand` 两处：
    - `opticalValid = (handState == 2 || handState == 1) && sampleFresh && cameraFresh;`（并令 `positionValid = opticalValid`）。
    - `opticalSequence` 在 `opticalFrameSequence <= 0` 时回退用 `sample.timeNs`，使 state 1 样本也有正序号。
- 其他已存在的未提交改动（`cv10_controller.c`、`cv10_launcher_pointer.hpp`、`cv10_spatial_launcher.cpp`、`Cv10SpatialLauncherActivity.kt` 等）属于此前会话，本轮未触碰。
- 版本口径：本轮**无本地提交**；远端分支未推送；无发布标签/附件；已发布版本仍是既有 v0.1.3 / v0.1.4-rc.1 等（见 `AGENTS.md`）。当前 APK 只是本地 debug 构建。

## 设备与安装包

- 设备：X4000（Galaxy Z Fold7），产品 `X4000_PRC`。无线 ADB：`192.168.0.155:46559`（旧交接写的 `5555` 已失效；先 `adb devices -l` 确认）。
- 包名：`org.cv10.monado.out_of_process.launcher_preview`，版本 `0.1.4-rc.14`（117），arm64 Debug / OutOfProcess。
- APK：`ports/Monado_CV10/src/xrt/targets/openxr_android/build/outputs/apk/outOfProcess/debug/openxr_android-outOfProcess-debug.apk`
- SHA-256：`EAF443AAE652F1EFAF4BB948E06A9C8E29DF6AEBE6EAE0B91868BFE81E1C6568`
- 构建命令（在 `F:\HUAWEI_CV10_EVO\ports\Monado_CV10`）：

```powershell
$env:JAVA_HOME='C:\Program Files\Java\jdk-21'
$env:ANDROID_HOME='C:\Users\zjuli\AppData\Local\Android\Sdk'
$env:GRADLE_USER_HOME='C:\Users\zjuli\.gradle'
$env:HOST_OS='windows'
.\gradlew.bat --console=plain -Pcv10Abi=arm64-v8a -Pcv10LauncherPreview=true -Pcv10KitSdkAssets=F:/HUAWEI_CV10_EVO/.research/kit-sdk-assets -Pcv10KitControllerModelDir=F:/HUAWEI_CV10_EVO/ports/Monado_CV10/.research/cv10-kit-models -Pcv10SnpeSdk=C:/Qualcomm/AIStack/SNPE/2.17.0.231124 -PpythonBinary=C:/Users/zjuli/AppData/Roaming/uv/python/cpython-3.14-windows-x86_64-none/python.exe :src:xrt:targets:openxr_android:packageOutOfProcessDebug
```

- 安装与进入 XR Home：

```powershell
adb -s 192.168.0.155:46559 install -r <apk>
adb -s 192.168.0.155:46559 shell monkey -p org.cv10.monado.out_of_process.launcher_preview -c android.intent.category.LAUNCHER 1
Start-Sleep -Seconds 5
adb -s 192.168.0.155:46559 shell input tap 540 2266   # 「应用」标签
Start-Sleep -Milliseconds 1500
adb -s 192.168.0.155:46559 shell input tap 540 1941   # 「打开 3D 启动器」
adb -s 192.168.0.155:46559 shell dumpsys activity activities | Select-String topResumedActivity
```

若未进入 `Cv10SpatialLauncherActivity`，用 `uiautomator dump /sdcard/ui.xml` + `adb pull`，再用 `.research/parse_ui2.py <xml> <out.txt>` 查按钮实际 bounds 后点击。覆盖安装后需重新走此流程。

- logcat：主缓冲已调为 16 MiB（`adb -s 192.168.0.155:46559 logcat -G 16M`，`logcat -g` 确认 main 16 MiB）。**重启/重连后可能恢复默认，测前务必确认**；每次测前 `adb -s 192.168.0.155:46559 logcat -c`。
- 抓取与统计：

```powershell
adb -s 192.168.0.155:46559 logcat -d -v threadtime > F:/HUAWEI_CV10_EVO/.research/device-diagnostics/2026-12-19/<name>.txt
& "C:/Users/zjuli/AppData/Roaming/uv/python/cpython-3.14-windows-x86_64-none/python.exe" F:/HUAWEI_CV10_EVO/.research/analyze_test12.py <log路径>
```

## 当前算法实现（PostureFusion.java）

调用签名：`synchronized double[] fusion(int hand, double[] q3, double[] q6, long opticalSequence, boolean valid6, boolean still, long nowNs)`，返回 xyzw，与 `GetSixDofPosture` 同处 HMD 世界坐标系；调用方 `Cv10KitTrackingService.readHand`。`still` 来自 `HandMotionGate.update`（HID IMU 静止判定）。

- 三态机：`0` 未锁定 / `2` 锁定 / `0xFF` 失效（与官方一致）。四元数域 `slerp` 替代官方欧拉角混合。
- 增益：`qGain` 初始 0.98，有效帧按 `0.9^(dt*72)` 衰减，约 0.3 s 收敛到光学姿态；`lossGain` 初始 0.8，失效帧按 `0.8^(dt*72)` 衰减，`<0.01` 归零（按 72 Hz 折算保证不同帧率时间常数一致）。
- 光学帧校验（对所有状态生效，含首锁/重锁）：
  - 重力一致性：`candidate = optical * inv(imu)`，倾角 `acos(1-2*(x²+z²)) <= 22°`；不通过 `reason=gravity`，**永不重锚**，直接拒绝。
  - 跳变：仅 `state==2` 时比较 `predicted = anchor*imu` 与 `optical`，`> 90°` 记 `reason=jump`。
  - 被拒期间：`logReject`（同原因 500 ms 节流）；仅当 `!still && reason=="jump"` 才累计重锚候选（与 `pendingQ` 相差 <15°、连续 ≥3 帧、持续 ≥1 s），满足才 `reanchor`（`lockTo(..., 0.98)`）；否则清空候选。`state==2` 被拒时 `qGain=0.98` 并 `followPredicted`（tau 80 ms），不冻结、不改锁定状态。
- `state==2`：
  - `still`：忽略光学；`imu!=null` 时 `qGain=0.98` 并 `followPredicted`（向 `anchor*imu` 按 80 ms 时间常数收敛），否则保持 outQ。
  - **进入静止第一帧**（`wasStill` false→true）若 `state==2 && imu!=null`：`anchor = outQ * inv(imu)`、`qGain=0.98`。静止入口用当前输出重捕锚点，避免切到锁定以来漂移的旧预测而出现 7–10° 台阶。
  - `!still && optical!=null`：`qGain *= 0.9^(dt*72)`，更新 `lastOpticalQ/lastImuQ`，`outQ = slerp(optical, predicted, qGain)`。
  - `!still && optical==null && rejected`：`qGain=0.98`，`followPredicted`。
  - `!still && optical==null && !rejected`：`state=LOST`、`lossGain=0.8`、事件 `optical-loss`、`lostBlend`。
- `state==LOST`：
  - `optical!=null`：若 `still && imu!=null`，以当前输出重捕锚点（`anchor=outQ*inv(imu)`）、`state=2`、`qGain=0.98`、事件 `relock`、`followPredicted`（不采用静止抖动光学帧）；否则 `lockTo(..., 0.98)`、事件 `relock`、直接返回光学姿态。
  - `optical==null`：`lossGain *= 0.8^(dt*72)`，低于 0.01 归零；`lostBlend = slerp(lastOpticalQ, predicted, lossGain)`。**归零后冻结在最后一次光学姿态**，不交给会漂移的 libctrl3dof 3DoF，避免丢失后原地打转。
- `state==0`：有光学即 `lockTo(..., 0.98)`（事件 `optical-lock`）；否则用 3DoF 占位。
- `reset()` 重置全部字段（含 `wasStill`、候选、日志节流）。
- 常量：`MAX_CORRECTION_TILT=22°`、`MAX_OPTICAL_JUMP=90°`、`REANCHOR_CLOSE=15°`、`REANCHOR_CONFIRM_COUNT=3`、`REANCHOR_CONFIRM_NS=1 s`、`PREDICT_TAU_SECONDS=0.08`、`NOMINAL_HZ=72`。
- 调试 tag：`Cv10HandEvent`（`fusion optical-loss/relock/reject/reanchor/optical-lock`、`pos lose/resume/first`、`motion still=true/false`）、`Cv10HandTrace`（每 250 ms 每手一条：hs/opt/pos/still/gyro/acc/rawAgeMs/rawState/rawSeq/rawP/rawQ/outQ/flag/outP/vel/q3）、`Cv10KitFusion`（每 250 次调用）、原生 `HANDLER_PNP`（`pnp result,method,P2PS/P2PF/TCKF,reproj,flag,match,posFailCount`）与 `HANDLER_VIO`（`vio lost need reset … blobEmptyNum`、`vioPose`）。

## 关键实测结论（为什么这样实现）

1. **官方只在 state==2 锁定，但本设备不能照搬**：快速运动时 HandSDK `state==2`（PnP）与 `state==1`（SDK 视觉惯性预测）每 10–20 ms 交替，state 1 姿态与下一次 state 2 仅差约 3°。test8 严格 state==2 导致 24 s 内 181 次 loss/relock（L 70/71、R 111/110），state 1 长段冻结（L 42.2→43.0 s 冻结，rawQ 已动 30°+），outQ-rawQ 最大 47.9°(L)/65.2°(R)。接受 state 1 后事件降到 7–20 对/轮。
2. **HandSDK 在 PnP 失败/环不可见时仍可能报 state==2 且位姿冻结**：test9 右手灯环未对准，ctl=1 P2PS 0 成功、PNPF 失败 962+、`posFailCount` 2551→3757、VIO `vio lost need reset … blobEmptyNum = 11`、rawP 冻结在 `-0.459,-0.345,-0.200` 而 gyro 达 8.34 rad/s。重新对准灯环后 test10 ctl1 P2PS 恢复 301 次。属硬件/视野问题，不是融合 bug。
3. **静止时 HandSDK 光学仍有 1–2° 抖动、20–33° 抖点、偶发 90–180° 翻转**：test10 静止 rawQ 每 250 ms 步进 p90 2.07°/1.49°、max 12.98°/18.68°，出现 `gravity errDeg=177.3` + 37 ms 内 3 次 reanchor；test11 20:27:50.6–51.7 L 在 P2PS 断 1.01 s 时 rawQ 翻转 163.8°（candidate 倾角 164.7°/179.1°），旧逻辑 300 ms 重锚致 outQ 跳 177.4°，恢复时又跳回 177.1°；R 静止 rawQ 抖 23.7°/25.8°，outQ max 步进 20.2°。因此最终方案：重力异常永不重锚；跳变被拒时沿 IMU 预测；静止完全忽略光学；进入静止重捕锚点；只有运动期持续 ≥1 s 的纯偏航新姿态才重锚。
4. **libctrl3dof 3DoF 偏航会缓慢漂移**：test12 中锚点捕获后约 9.5 s 快速运动，预测相对光学漂移约 1°/s（静止时 q3 几乎不动、rawQ 已偏离约 8–10°）。所以失锁 `lossGain` 归零后冻结在最后光学姿态而不是交给 3DoF；静止入口也不能直接切旧预测，必须用当前输出重捕锚点。
5. **采样率不是瓶颈**（test11 131 s / test12 34 s 统计）：融合查询 214–219 Hz/手；HandSDK 位姿输出 42–45 Hz；PnP 尝试约 45 Hz/手，其中 P2PS 成功仅 9–14 Hz；查询时 HandSDK 位姿年龄 p50 3 ms / p90 6 ms / p99 10 ms / max 15 ms。主要延迟来自相机帧周期（约 23 ms）与 HandSDK 处理，不是融合查询频率。

## 测试迭代记录

| 轮次 | 时间 / 时长 | 构建 | 关键结果 |
|---|---|---|---|
| test8 | 20:11–20:12 / 24 s | 严格 state==2 版 | 181 次 loss/relock，state 1 冻结，outQ-rawQ max 47.9°/65.2° → 接受 state 1 |
| test9 / 9b | 20:15–20:16 | 接受 state 1 | 事件 16+20；左手 P2PS 189 成功；右手 P2PS 0 成功、VIO blobEmptyNum=11（灯环未对准） |
| test10 | 20:21–20:22 | 重锚确认/静止低通前 | 右柄重新对准后 ctl1 P2PS 301 成功；静止 gravity reject + 3 次 reanchor（177°）风暴，outQ 被带偏 5.18°；活跃段因 256 KiB 缓冲丢失 → 扩至 16 MiB |
| test11 | 20:25:46–20:27:58 / 131 s，5.68 MB | `618FDEAC…87A5B8` | 运动误差 L max 2.68° / R max 3.47°，L 19 对 / R 30 对 loss/relock；静止 L 1 s 翻转 163.8° 触发 177° 重锚来回跳、R 抖 25.8° 带动 outQ 20.2° → 重力检查全覆盖、静止忽略光学、跳变沿 IMU 预测、仅 ≥1 s 纯偏航重锚 |
| test12 | 20:40:04–20:40:38 / 34 s | `CE3E4301…0DD62D` | 0 reject/reanchor；运动 max 1.73°/1.87°；静止输出平稳但存在 8–10° 静态偏差，停止瞬间 R 台阶 6.7°（旧锚点漂移）→ 静止入口用当前输出重捕锚点 |
| test13 | 20:42:41–20:46:47 / 245.6 s，10,564,141 B | `EAF443AA…C6568` | **通过**：0 reject/reanchor；L/R 各 7 对 4–6 ms loss/relock；静止 outQ p90 1.24–1.35°、max 1.84–2.44°，rawQ 14.5° 跳点被抑制；运动 outQ-rawQ p90 1.36–1.40°、max 8.16°/6.95°（重锁瞬态，0.25 s 收敛）；PnP L 3009 次（12.2 Hz，reproj p50 0.233 px）、R 3387 次（13.8 Hz，p50 0.258 px） |

### test13 细节补充

- 事件：L `motion still` 4 次、7 对 optical-loss/relock；R 2 次、7 对；全部 4–6 ms 内恢复。
- 静止段 `|rawQ-outQ|`：L p50 1.32° / p90 2.45° / max 12.28°；R p50 1.80° / p90 4.88° / max 8.28°。这是长时间静止中 rawQ（光学）缓慢漂移而输出按 IMU 保持所致，输出本身平滑（见上），恢复运动后 qGain 在约 0.3 s 内平滑收敛回光学（如 R 20:45:03.392 err 8.3° → 03.641 3.7° → 03.895 0.0°）。
- 静止中 rawQ 跳点：20:44:59.075→59.305 rawStep 14.5°（outStep 1.0°）、59.831→00.083 rawStep 14.1°（outStep 0.7°）、00:00.589→00.818 rawStep 6.7°（outStep 0.0°）、01:01.321→01.574 rawStep 7.4°（outStep 0.1°）。
- 运动 P2PS 缺口：20:45:08.215–08.820（0.61 s）、20:45:10.088–12.683（2.60 s），均由 state 1 接管，`max|rawQ-outQ|=1.4°`；但这两段 `rawP` 冻结（位置保持），整个 test13 移动采样中 rawP 冻结比例 L 14/96、R 7/100。
- 静止 P2PS 缺口（双手移出视野/放下）：L 最长 9.07 s（20:44:25.951–35.017）、R 最长 1.89 s，期间输出保持平稳。

## 已知剩余问题与建议下一步

1. **移动中 PnP 断档时位置保持**：test13 20:45:10.088–12.683 L 快速挥动中 P2PS 断 2.60 s，`rawP` 不变、位置保持最后值（姿态仍由 state 1 连续跟踪，误差 ≤1.4°）。若用户感知位置卡住/延迟，下一步只改位置滤波/预测（例如评估官方 HandSDK 位置预测或 PosePredict 的使用），仍不得触碰坐标/模型/校准。
2. **极快运动重锁瞬态**：重锁瞬间 `qGain=0.98` 使 outQ 与 rawQ 短暂相差 7–8°（13.6 rad/s 时），约 0.25 s 收敛到 1.6–1.9°。如实机可感知再评估重锁 qGain 策略，但改小可能引入抖动，需实测对比。
3. **长时间静止的光学漂移**：静止期间 rawQ 相对 outQ 可漂到 5–8°（max 12.3°），恢复运动后 0.3 s 平滑校正；实机确认是否可见回弹。
4. **上游 PnP 成功率与灯环可见性**：PnP 成功 12–14 Hz；静止遮挡可达 9 s；右手柄灯环未对准会出现 PnP 0 成功、VIO `blobEmptyNum=11`、rawP 冻结但 HandSDK 仍报 state=2（test9）。测试前确认双柄已唤醒、灯环点亮且处于定位器视野。
5. **logcat 缓冲**：16 MiB 设置重启/重连后可能失效，测前 `adb logcat -g` 确认，并先 `logcat -c`。
6. **参考项目评估**：`https://github.com/daidai1215/CV10MacDesktop` 采用纯 100 Hz 手柄 IMU + 出厂 flash 标定（handleToImu/gBias/aBias）+ 重力锁定 Mahony + 1-Euro + 手臂模型，光学仅做一次性偏航校准（`optical_locked` 注释 “No optical position tracking”，`optical_weight` 恒 0）。它印证了连续光学不可靠，可借鉴 IMU 去重/静止判定/一次性 yaw 校准防翻转/原始 HID scale（`KIT_ACC_SCALE=0.0047884039`、`KIT_GYR_SCALE=0.0021305280`）；但没有真实 6DoF 位置、是 macOS/Swift 实现、坐标系与校准不同，不能整体替换当前 HandSDK + 融合方案，也不能照搬其坐标/模型。
7. **发布**：稳定后如需发布，按 `README.md` 与 `AGENTS.md` 规则把标签固定到已推送提交、记录 APK SHA-256 和实机读数；当前仅本地 debug 构建，无提交/推送/标签。

## 诊断资产索引

- 日志（`.research/device-diagnostics/2026-12-19/`）：`test8-official-fusion.txt`、`test9-state1.txt`、`test9b-state1.txt`、`test10-realigned.txt`、`test11-realigned.txt`、`test12-stillfix.txt`、`test13-stillanchor.txt`。
- 分析脚本（`.research/`）：`analyze_test12.py`（接受日志路径参数，输出事件、outQ/rawQ 误差与步进、PnP 缺口等完整统计）、`analyze_test13b.py`（过渡窗口与静止跳点细节）、`analyze_rates.py`（采样率）、`analyze_test10.py` / `analyze_test10b.py` / `analyze_pnp.py` 等。
- 分析输出：`.research/test13-analysis.txt`、`.research/test13b-windows.txt`、`.research/test10-analysis.txt` 等。
- 构建日志：`.research/cv10-build-20261219b.log`、`…c.log`、`…d.log`、`…f.log`（f 为当前 APK）。
- 官方证据：`.research/hvrsdk-libs/pf_disasm.txt`、`official_pf_pdc.txt`、`official_ctrl_pdc.txt`。

## 交接核对清单

```powershell
# 仓库状态（不要修改工作树）
git fetch origin --tags
git status --short --branch
git log --oneline --left-right HEAD...origin/codex/cv10-phase1
git -C ports/Monado_CV10 rev-parse HEAD
git -C ports/Monado_CV10 status --short -- src/xrt/targets/openxr_android/src/main/java/org/freedesktop/monado/openxr_runtime/PostureFusion.java src/xrt/targets/openxr_android/src/main/java/org/freedesktop/monado/openxr_runtime/Cv10KitTrackingService.java

# 设备与日志
adb devices -l
adb -s 192.168.0.155:46559 logcat -g
adb -s 192.168.0.155:46559 shell dumpsys activity activities | Select-String topResumedActivity
adb -s 192.168.0.155:46559 logcat -d -s Cv10HandEvent -s Cv10HandTrace | Select-Object -Last 10
```

复测流程：确认 APK SHA-256 为 `EAF443AA…C6568` 且双柄已唤醒、灯环可见 → `logcat -c` → 静止 10–20 s → 快速挥动 → 移出/移回视野 1 s 与 3–5 s → 抓取日志 → 用 `analyze_test12.py` 分析。
