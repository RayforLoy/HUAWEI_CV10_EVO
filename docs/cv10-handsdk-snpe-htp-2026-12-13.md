# CV10 原厂 HandSDK 的 SNPE HTP 移植记录

日期：2026-12-13  
目标设备：X4000（SM6450，arm64-v8a）  
运行时：SNPE 2.26.2，DSP_FIXED8_TF / HTP V73

## 当前实现

OpenXR 手柄通路继续使用原厂 `libVR6Dof.so`。新增的 `libhiai.so` 兼容层实现 HandSDK 实际调用到的 HiAI ModelManager 接口，并把原模型推理转交给 SNPE。兼容层只请求 `DSP_FIXED8_TF`；HTP 不可用或建图失败时会返回错误，不允许 CPU 回退。

原厂 `.om` 的计算图导出为 ONNX，再转换为 SNPE DLC。OM 的双目输入是两张 640×480 Y8 图；原 AIPP 输出为 `[2,1,352,480]`，执行双线性缩放、减 16 和除以 255。适配层复现该预处理，把 SNPE 的两个输出头转换回 HiAI 所需的 NCHW 输出布局。

HTP DLC：`SDmmm1_fp16_480_640_htp.dlc`，SHA-256 `C344998E4B40F4C49FE933303C243FB04CC1EC340A89222C0119870924088175`。当前校准集是合成的双眼 LED 图样，只能用于打通 HTP 构建和推理路径；尚未用真实相机帧或 P40 Pro+ 原版 HiAI 输出验证模型精度。

主要实现文件：

- `ports/Monado_CV10/src/xrt/targets/openxr_android/src/main/cpp/cv10_hiai_compat.cpp`
- `ports/Monado_CV10/src/xrt/targets/openxr_android/src/main/cpp/hiai_compat/include/`
- `ports/Monado_CV10/src/xrt/targets/openxr_android/src/main/cpp/cv10_kit_slam.cpp`
- `ports/Monado_CV10/src/xrt/targets/openxr_android/src/main/java/org/freedesktop/monado/openxr_runtime/Cv10KitHands.java`
- `ports/Monado_CV10/src/xrt/targets/openxr_android/build.gradle`
- `ports/Monado_CV10/src/xrt/targets/openxr_android/src/main/AndroidManifest.xml`

## 构建

本机 Qualcomm AI Runtime SDK 解压目录为 `.research/qairt_native/qairt/2.26.2.240911`；经转换的 HTP DLC 放在 `.research/kit-sdk-assets/cv10-kit-sdk/SDmmm1_fp16_480_640_htp.dlc`。在 `ports/Monado_CV10` 下运行：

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
  '-Pcv10SnpeSdk=../../.research/qairt_native/qairt/2.26.2.240911' `
  $pyarg ':src:xrt:targets:openxr_android:packageOutOfProcessDebug'
```

## 验证记录

- 2026-12-13：SNPE 主机工具以 CPU runtime 对零输入完成 DLC 图推理；这只验证 DLC 可加载、输入输出节点匹配，不代表设备使用了 NPU。
- 2026-12-13：Debug APK 构建成功并安装到 ADB 设备 `192.168.0.155:37195`（X4000）。已安装包 SHA-256 为 `26DC7BA917795C4D0DB596CCD7B7333D456524ACD04270479656DD57A0924D91`，版本 `0.1.4-rc.14`。修正 CMake runtime byproducts 后，当前本地 APK SHA-256 为 `F99F862FA381660447E9B798D3A2EF505412A96F3853BB8C27D8CC04F8C41964`，大小 87,762,051 字节；仍使用 SNPE 2.26.2，尚未安装或作为 HTP 验收包。
- X4000 系统自带的 `libSNPE.so` 报告版本为 `2.17.0`，HTP V73 skel 位于 `/system/app/ArLauncher/lib/arm64`。本地转换与 APK 当前使用 SNPE `2.26.2.240911`。用 Qualcomm arm64 `snpe-net-run --use_dsp` 在 X4000 实跑时，FastRPC 成功打开 V73 skel，但 QNN 返回 `QNN_COMMON_ERROR_INCOMPATIBLE_BINARIES`，随后 Conv2D 校验失败，因此当前模型**尚未在该设备完成 NPU 推理**。需要先取得与设备系统版本匹配的 SNPE 2.17 SDK/转换器，再重新生成 DLC 和 APK；不能把这次运行记为 NPU 通过。
- 进一步用设备系统 SNPE 2.17 的 C API（避免 2.26 `snpe-net-run` 的新符号）直接加载当前 DLC：`CPU_FLOAT32` 与 `DSP_FIXED8_TF` 都在 `SNPEBuilder_Build` 阶段失败。说明问题还包括 2.26 DLC 与 2.17 runtime 不兼容；仅换成设备的 2.17 `.so` 无法解决，必须用 2.17 转换器重新生成 DLC。
- 设备端应用内的回放链路也尚未验证。取得匹配 SDK 并重建后，在套件页点一次“Replay both 6DoF controllers”（约 10 秒），检查 `Cv10SnpeHiai` 日志出现 `Loaded DLC on SNPE DSP/HTP`，再核对 HTP 后端执行记录。当前本机没有 SNPE 2.17.0.231124 SDK；本地 Qualcomm 下载目录只包含 2.26.2.240911。Qualcomm 当前公开直链只列 2.26.2，QPM 下载流程要求 Qualcomm ID；尚未确认 QPM 是否仍提供设备需要的 2.17.0.231124。
- 实时追踪仍需连接定位器和相机后做秒级短测；再连接 P40 Pro+，采集原版 HiAI 的输入输出作数值对照，并用真实帧重新校准 DLC。

## 设备日志

```powershell
adb -s 192.168.0.155:37195 logcat -c
# 在设备上启动套件回放后：
adb -s 192.168.0.155:37195 logcat -d -s Cv10SnpeHiai SNPE adsprpc
```

判定 HTP 推理成功时需保留构建 APK 哈希和包含 `Loaded DLC on SNPE DSP/HTP` 的设备日志。`Cv10KitSlamProbe` 的头部 SLAM 帧计数不能用来证明 HandSDK 的 HTP 模型已运行。
