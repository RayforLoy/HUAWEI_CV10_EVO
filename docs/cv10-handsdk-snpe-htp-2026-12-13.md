# CV10 原厂 HandSDK 的 SNPE HTP 移植记录

日期：2026-12-15
目标设备：X4000（SM6450，arm64-v8a）
运行时：SNPE 2.17.0.231124，DSP_FIXED8_TF / HTP V73

## 当前实现

OpenXR 手柄通路继续使用原厂 `libVR6Dof.so`。新增的 `libhiai.so` 兼容层实现 HandSDK 实际调用到的 HiAI ModelManager 接口，并把原模型推理转交给 SNPE。兼容层只请求 `DSP_FIXED8_TF`；HTP 不可用或建图失败时会返回错误，不允许 CPU 回退。

原厂 `.om` 的计算图导出为 ONNX，再转换为 SNPE DLC。OM 的双目输入是两张 640×480 Y8 图；原 AIPP 输出为 `[2,1,352,480]`。适配层执行双线性缩放并除以 255，把 SNPE 的两个输出头转换回 HiAI 所需的 NCHW 输出布局。2026-12-15 的 P40 数值对照已证实不能减 16：`mean_chn_0=0`，`csc_switch=false`，`input_bias_0=16` 属于未启用的颜色转换。

当前 HTP DLC：`SDmmm1_fp16_480_640_htp.dlc`，SHA-256 `13DAC5F4121E9189B55A267F3DB16AC4D10FE60C74ABB926A0E2A42C78D74F4C`，W8A8、32 位偏置。已恢复首层卷积的融合 ReLU，并用 32 组合成曝光/LED 图样重新校准。P40 原版 HiAI 同输入数值对照已完成；浮点图已接近原厂，HTP 量化仍有明显误差，真实相机帧校准与 Wolvic 追踪验收待完成。旧模型 `8A700C…031EAE` 漏掉了布尔类型的 `relu_flag`，不能再用作验收基线。

主要实现文件：

- `ports/Monado_CV10/src/xrt/targets/openxr_android/src/main/cpp/cv10_hiai_compat.cpp`
- `ports/Monado_CV10/src/xrt/targets/openxr_android/src/main/cpp/hiai_compat/include/`
- `ports/Monado_CV10/src/xrt/targets/openxr_android/src/main/cpp/cv10_kit_slam.cpp`
- `ports/Monado_CV10/src/xrt/targets/openxr_android/src/main/java/org/freedesktop/monado/openxr_runtime/Cv10KitHands.java`
- `ports/Monado_CV10/src/xrt/targets/openxr_android/build.gradle`
- `ports/Monado_CV10/src/xrt/targets/openxr_android/src/main/AndroidManifest.xml`

## 2026-12-15 原厂数值对照与修正

P40 Pro+ 已启用无线 ADB `192.168.0.120:5555`，安装的华为 VR SDK Service 为 3.5.0.82。CV10 接入后用户确认原厂双柄稳定跟随。原厂日志报告 SLAM 图像 15 fps、控制器图像 30 fps、双柄 IMU 约 99 Hz。

新增 `tools/cv10_handsdk/hiai_reference_runner.cpp`，用 P40 固件 `/system/lib64` 的 HiAI 100.521.020.100 调用原始 OM，指定 NPU，同步导出两组 NCHW FP16 输出。各探针成功返回 `Process status=0`，耗时约 3.7–4.4 ms。不能把 APK 附带的旧版 HCL 与当前固件前端混装，否则会走不完整的运行时并载入失败。

通过相同的 614,400 字节双目输入发现两处转换错误：`0/Conv2D` 的 `relu_flag` 为布尔型，旧导出器按整数读取而漏掉首层融合 ReLU；预处理把 CSC 的偏置 16 错当成均值。已修复并记录在 `tools/cv10_handsdk/export_om.py` 与运行时兼容层。

| 探针 | 原厂 HiAI 与修正浮点图的 RMSE，头 0 / 头 1 |
| --- | --- |
| 全零 | 0.000571 / 0.000517 |
| 灰度 32 | 0.000362 / 0.000337 |
| 灰度 128 | 0.000368 / 0.000305 |
| 灰度 255 | 0.000321 / 0.000282 |

这些浮点 SNPE CPU 对照只用于隔离模型转换误差，部署继续使用 X4000 DSP/HTP。当前 W8A8 HTP 图已执行相同输入；零输入两头 RMSE 为 0.0218 / 0.0151，亮点图为 0.0520 / 0.0526，仍需真实图像校准。W8A16 探针误差更大，已排除。完整输入摘要与数值见 `research/evidence/cv10-hiai-htp-model-parity-2026-12-15.json`。

兼容层在 Debug 构建也启用 `-O2`；原厂 HandSDK 模式取消重复 OpenCV 视觉定位器，由原厂 SLAM 提供头位姿。调试版每个会话只保存最初三个模型输入为 `files/cv10-6dof-hand-sdk/hiai-input-{0,1,2}.y8`，后续会话覆盖，Release 不保存图像。

修正 Debug APK 已构建并安装到 X4000，SHA-256 `4744B2193C442640D19AF74720A393C7A46B9784E14EDA0C601267C8193E4975`。本轮末设备仍接在 P40，等待接回 X4000 采实际模型输入、在 P40 重放同一帧并完成 Wolvic 秒级验收。该 APK 的手柄跟随还未获用户确认。

## 模型转换与量化

本机 SNPE SDK 位于 `C:\Qualcomm\AIStack\SNPE\2.17.0.231124`。转换器的 Python 扩展要求 Python 3.8；使用隔离环境 `C:\Users\zjuli\AppData\Local\uv\venvs\snpe217-conversion`，安装了 `numpy==1.23.5`、`onnx==1.12.0`、`protobuf==3.19.6`、`packaging==21.0`、`six==1.16.0` 和 `PyYAML==6.0.1`。ONNX 图由 `tools/cv10_handsdk/export_om.py` 从原厂 OM 导出；外部 GE protobuf 依赖和原版 HiAI 对照程序的用法见 `tools/cv10_handsdk/README.md`。

```powershell
$root='C:\Qualcomm\AIStack\SNPE\2.17.0.231124'
$python='C:\Users\zjuli\AppData\Local\uv\venvs\snpe217-conversion\Scripts\python.exe'
$env:VIRTUAL_ENV='C:\Users\zjuli\AppData\Local\uv\venvs\snpe217-conversion'
$env:SNPE_ROOT=$root
$env:PYTHONPATH=(Join-Path $root 'lib/python')
$env:PATH=(Join-Path $root 'bin/x86_64-windows-msvc')+';'+(Join-Path $root 'lib/x86_64-windows-msvc')+';'+$env:PATH
& $python (Join-Path $root 'bin/x86_64-windows-msvc/snpe-onnx-to-dlc') `
  --input_network .research/SDmmm1_fp16_480_640.onnx `
  --output_path .research/SDmmm1_fp16_480_640_snpe217.dlc `
  --model_version cv10_hand_sdk --out_node hand_head_0 --out_node hand_head_1
& (Join-Path $root 'bin/x86_64-windows-msvc/snpe-dlc-quant.exe') `
  --input_dlc .research/SDmmm1_fp16_480_640_snpe217.dlc `
  --input_list .research/snpe-calibration/input_list.txt `
  --output_dlc .research/SDmmm1_fp16_480_640_snpe217_htp.dlc `
  --use_enhanced_quantizer --use_adjusted_weights_quantizer `
  --use_symmetric_quantize_weights --axis_quant
Copy-Item .research/SDmmm1_fp16_480_640_snpe217_htp.dlc `
  .research/kit-sdk-assets/cv10-kit-sdk/SDmmm1_fp16_480_640_htp.dlc -Force
```

## 构建

在 `ports/Monado_CV10` 下运行：

```powershell
$env:JAVA_HOME='C:\Program Files\Java\jdk-21'
$env:ANDROID_HOME='C:\Users\zjuli\AppData\Local\Android\Sdk'
$env:HOST_OS='windows'
$python='C:\Users\zjuli\AppData\Roaming\uv\python\cpython-3.14-windows-x86_64-none\python.exe'
$env:Python3_EXECUTABLE=$python
$env:Python_EXECUTABLE=$python
$env:PYTHON_EXECUTABLE=$python
$env:Python3_ROOT_DIR=(Split-Path $python)
$env:PATH=(Split-Path $python)+';'+$env:PATH
$pyarg='-PpythonBinary='+$python
.\gradlew.bat --console=plain --no-build-cache `
  '-Pcv10Abi=arm64-v8a' '-Pcv10LauncherPreview=true' `
  '-Pcv10KitSdkAssets=../../.research/kit-sdk-assets' `
  '-Pcv10SnpeSdk=C:/Qualcomm/AIStack/SNPE/2.17.0.231124' `
  $pyarg ':src:xrt:targets:openxr_android:packageOutOfProcessDebug'
```

## 验证记录

- 2026-12-14：SNPE 2.17.0.231124 转换器从原厂 OM 导出的 ONNX 成功生成 DLC，2.17 量化器生成 HTP DLC；最终 DLC SHA-256 为 `8A700C4BBF9BDACF63EABF180C0E97744403A75A9F41933CB429909255031EAE`。校准集仍为 12 组双目 LED 合成图样，精度需后续用真实帧与 P40 Pro+ 原版 HiAI 输出对照。
- 2026-12-14：同版 SNPE `snpe-net-run.exe` 在主机 CPU 上成功执行零输入，模型输入和两个输出节点均匹配。
- 2026-12-14：X4000 上用 SNPE `2.17.0.231124161510_65373` 的 arm64 `snpe-net-run --use_dsp` 成功执行。设备端诊断日志含 `HTP Subnet 0` 和卷积层周期；输出头文件大小分别为 95,040 和 23,760 字节。这确认模型已在 X4000 的 HTP/NPU 上实际推理。
- 原厂 `libVR6Dof.so` 的 C++ ABI 与兼容层核对后发现，原厂 `AiModelDescription::GetName()` 返回字符串引用，而公开示例头文件声明为值返回；已按原厂二进制 ABI 修正兼容头文件，避免 `SNPE` 建图后因返回约定不一致崩溃。
- 2026-12-14：最终 Debug APK 构建成功并安装到 `192.168.0.155:37195`（X4000），版本 `0.1.4-rc.14`，SHA-256 `1174803B8B52BE7D7439C2FF98F8FB079563F9437F928E9446251EA44A3F418F`，大小 71,347,164 字节。
- 应用内离线回放日志确认 `Loaded DLC on SNPE DSP/HTP` 及 `Completed HTP hand inference 1`，该次回放进程保持运行。回放送入的是空白双目帧，左、右手状态均为 255；这验证应用的 HandSDK→HiAI 兼容层→SNPE HTP 调用链，不代表真实手柄已被检测。
- 2026-12-15：X4000 实时 HandSDK→HiAI 兼容层→SNPE 2.17 HTP 调用链成功，设备日志出现 `Completed HTP hand inference 1–3`；一轮有效位姿窗口累计 UVC 788 帧、SDK 接受 662 帧、位姿查询成功 660/662。状态采样左右多数为 255，偶尔为 1/2；用户在 Wolvic 反馈手柄可见但跟随错误，随后又有闪烁，头部新会话仍间歇回到 3DoF。当前代码增加精确时间位姿回退与 250 ms 门限、HandSDK 标记修正、拒帧容错、成对 SLAM/HandSDK 重启、重启校准重试与末帧保持；USB Host 追踪改用 `connectedDevice` 前台服务，Camera2 预览仍用 camera 类型。重插后一个窗口 SLAM 仍 0 位姿，后续有窗口恢复到数千位姿；追踪尚未稳定通过 Wolvic。最新 Debug APK SHA-256 `4BE7BC4F0F45ED249845E0C8C428AACA47305A2D8A9CF514F45F88EA6FE5A141`。P40 Pro+ 目前未连接，原版 HiAI 数值对照与真实图像精度验证待进行。

## 设备日志

```powershell
adb -s 192.168.0.155:37195 logcat -c
# 在设备上启动套件回放后：
adb -s 192.168.0.155:37195 logcat -d -s Cv10SnpeHiai SNPE adsprpc
```

判定 HTP 推理成功时需保留构建 APK 哈希和包含 `Loaded DLC on SNPE DSP/HTP` 的设备日志。`Cv10KitSlamProbe` 的头部 SLAM 帧计数不能用来证明 HandSDK 的 HTP 模型已运行。

## 2026-12-15 实时复测补记

P40 Pro+ 已接入 ADB。原厂 `com.huawei.hvrsdkserverapp` 3.5.0.82 使用 HiAI NPU 成功处理同批实拍双目输入，原厂手柄追踪稳定；X4000 部署继续经 SNPE 2.17 DSP/HTP V73 调用量化移植模型，二者的实时跟踪表现仍有差距。

在 X4000 实时会话中观察到：UVC 到帧约 16–19 Hz，`image_imu_delta_ms` 约 64–67 ms，送入 HandSDK 的帧持续增长，HTP `Completed HTP hand inference` 持续成功，SLAM 持续产生头部位姿。早期位姿采样为左右 `255:lost`；稍后样本变为 `1:valid`，但数值在几厘米范围内抖动。用户反馈手柄可见但卡顿、不跟手且主要原地旋转。USB 视频队列长度保持 0–1，替换帧为 0；当前证据指向移植模型检测稳定性/位姿输出误差，尚不能归因为采集积压。

新 Debug 构建在 `cv10_hiai_compat.cpp` 中保存前三次输入对应的两路 HTP FP16 输出：`hiai-output-{0,1,2}-{0,1}.fp16`。可将其与 P40 原版 HiAI 对同名 `hiai-input-{0,1,2}.y8` 的结果进行同输入对照。新 APK SHA-256：`4F059A7548F975486EBD3C3877163BC2976E2CA0D674C2AA06420EA064725F07`。此包已安装到 X4000；覆盖安装停止了原追踪服务，后续验收需重新进入 Wolvic 套件会话并确认 `Cv10KitTrackingService` 已启动，再采集输入、输出与手柄平移结果。该版本未完成 Wolvic 手柄平移验收。

## 2026-12-15 同帧对照与坐标系试验

- 三组 X4000 实时相机输入分别在 X4000 SNPE HTP 与 P40 Pro+ 原版 HiAI NPU 上执行。两路输出在三组帧上的相关系数均约 0.9992–0.9993、余弦相似度约 0.9998；均值绝对误差约 0.0073–0.0079。此结果只覆盖会话开始时的三组采样，不能说明整个移动过程模型都等价。逐帧数据见 `research/evidence/cv10-hiai-htp-model-parity-2026-12-15.json`。
- 前一会话日志中有持续的 `valid/lost` 切换与位置跳变，但这些记录来自安装更新前仍驻留的进程，不能作为坐标修正版的测试结果。更新后已强制结束旧运行时并重启 Wolvic；此时追踪服务尚未重新开启。
- 新实验构建将 HandSDK 手柄局部位姿与头部 SLAM/HMD 姿态合成后再发给 OpenXR，并记录合成前后的坐标。APK SHA-256 `48DC09668C08C8963EDD326E3A143F9BDA8F742527E56897ED4D8364076F36EF`。该坐标系假设仍待实机验证；只有在新服务启动后的日志与镜片移动测试通过后才能保留为修复。

## 2026-12-15 坐标回退与当前验收状态

- 2026-12-15 20:14 的构建在定位器 USB 已枚举但权限/服务启动存在竞态时，仍将头显选为 `6DoF locator kit`。用户随后确认头部恢复 6DoF。前一版曾把 HandSDK 手柄位姿再乘一次 HMD 位姿；用户观察到手柄因此随头移动，现已撤销该二次变换，重新直接使用 OEM `fmt:pose@org:vr6dof` 位姿作为共享世界坐标的圆环原点。最新 APK SHA-256 `9C705E77C2C8D3F7113F4EE6A17E4EE10F665F2D5D17C4556E89D14C4B31018A`，已安装并重启运行时，仍待该构建下的短测确认。
- 最新实现在创建 XRT 头显时依据已枚举的 CV10 定位器预留 6DoF，避免 USB 授权发生在设备创建之后导致整场会话锁在 3DoF；SLAM Java `nanoTime` 通过运行时偏移换算成 Monado 单调时钟。设备日志确认新路径选择 `6DoF locator kit`，用户确认头部 6DoF 恢复。
- Oculus Touch 适配添加了绕手柄本地圆环轴 180° 的朝向修正，中心位置不变。扳机/射线朝向尚未收到本构建实测结果。HandSDK 位姿仍有 `valid/lost` 跳变和位置大幅跳变，圆环中心的世界位置追踪尚未验收通过。
- 光晕排查：Wolvic 对当前运行时查询到的 `XR_EXT_eye_gaze_interaction` 明确报告不支持眼动交互，因此不是眼动硬件返回的 gaze pose。CV10 启动器代码会在控制器射线命中交互平面时绘制圆环指针；外显截图也观察到启动页光标环。用户反馈浏览器及其他应用的平面也有光晕，需用运行时内置截图确认光晕是否随指针/射线移动；SurfaceFlinger 外显截图只作初筛。

## 2026-12-15 用户反馈后的坐标修正

用户在前一版头部坐标合成构建上确认“手柄随头移动”，说明把 HandSDK 位姿再次乘头部姿态造成了双重变换。最新构建 `9C705E77C2C8D3F7113F4EE6A17E4EE10F665F2D5D17C4556E89D14C4B31018A` 已撤销该合成，直接使用 HandSDK `fmt:pose@org:vr6dof` 坐标作为共享世界中的圆环位置，同时保留头部 6DoF 路径修正及圆环轴 180° 朝向实验。此版已部署，用户尚未反馈这一版的手柄效果。

最新运行日志显示 OpenXR 选中 `6DoF locator kit`，SLAM 持续出头位姿；手柄 HandSDK 状态仍会在 `valid/lost` 间跳变，采样位置也有大幅变化，稳定性及触发朝向仍未验收。用户报告“偶尔跟手、经常丢失、朝向错误、位置未按圆环校准”。

- 光晕排查：Wolvic 关闭了眼动交互，启动器的控制器射线确实会在平面绘制圆形指针环，但这不能解释浏览器和其他平面上的水波光晕。后续 A/B 已确认关闭中心锐化后光晕消失；用户正在添加应用截图入口以获取镜片对照图。

## 2026-12-15 中心锐化 A/B 排查

用户在 X4000 上实测确认：关闭 `enableEnhancedRenderMode` 后，浏览器和其他平面上的圆形水波光晕消失。因此不只是指针环；关闭中心锐化是有效修复。

中心锐化已在 source 中硬禁用，设置项也已移除；视图合成和超采样仍保留。这项变更已提交（Monado `3a00c0fd3`，主仓库 `51485e8`），按要求尚未重建 APK。
