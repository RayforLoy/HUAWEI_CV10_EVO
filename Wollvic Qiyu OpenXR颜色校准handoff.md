# Qiyu Wolvic OpenXR 颜色校准交接

## 结论

Qiyu 镜片偏白的根因是颜色被编码两次：

1. Wolvic/WebGL 输出的内容已经是 sRGB。
2. Qiyu OpenXR 合成器把 `GL_RGBA8` swapchain 当作线性数据，再编码一次 sRGB。
3. 如果应用端还启用 `GL_FRAMEBUFFER_SRGB_EXT`，可能发生第三次转换。

最终方案是：

- Qiyu 优先选择 `GL_SRGB8_ALPHA8` swapchain。
- 支持 `GL_EXT_sRGB_write_control` 时关闭 `GL_FRAMEBUFFER_SRGB_EXT`。
- 运行时支持 `XR_FB_color_space` 时优先设置 `XR_COLOR_SPACE_REC709_FB`。
- 保留格式回退和 `QIYUCOLOR` 诊断日志，避免不同固件/GPU 上直接失败。

## 根因证据

PM5544 测试图在修复前出现明显的线性→sRGB 二次编码：

```text
189 -> 224
130 -> 190
```

这与“已经是 sRGB 的内容被当线性数据再次编码”的表现一致。仅关闭 framebuffer sRGB、不改变 swapchain 格式，实测不能解决问题。

## 源码位置

文件：`app/src/openxr/cpp/DeviceDelegateOpenXR.cpp`  
编译宏：`QIYU`  
Gecko 版本：`1.11.38`

补丁快照：`.research/tmp-qiyu-color-stash.patch`

该补丁是 UTF-16LE，且包含颜色之外的其他改动。只交接颜色方案时，应提取 `DeviceDelegateOpenXR.cpp` 的颜色相关 hunk，不要直接整套应用。

## 1. Swapchain 选择

`State::GetSwapChainCreateInfo()` 增加 Qiyu 专用分支：

```cpp
#if defined(QIYU)
  if (swapchainFormats.empty()) {
    InitializeSwapChainFormats();
  }

  int64_t colorFormat = 0;
  const char* selectedBy = "qiyu_srgb_swapchain";

  // 可选调试覆盖：debug.wolvic.qiyu.color_format
  // auto / rgba8 / srgb8 / rgba16f

  if (colorFormat == 0 && SupportsColorFormat(GL_SRGB8_ALPHA8)) {
    colorFormat = GL_SRGB8_ALPHA8;
  }

  if (colorFormat == 0) {
    const int64_t fallbackFormats[] = {
        GL_RGBA8, GL_RGB10_A2, GL_RGBA16F, GL_RGBA32F};
    // 按运行时实际枚举顺序选择第一个受支持的 fallback
  }

  CHECK_MSG(colorFormat != 0,
            "Runtime doesn't support an OpenXR color format suitable for Qiyu");
  colorSwapchainFormat = colorFormat;
#endif
```

默认优先级：

1. `GL_SRGB8_ALPHA8`
2. 运行时枚举顺序中的 `GL_RGBA8`
3. `GL_RGB10_A2`
4. `GL_RGBA16F`
5. `GL_RGBA32F`

`colorSwapchainFormat` 会保存最终选择，供诊断日志使用。

## 2. Framebuffer sRGB

初始化时检测 `GL_EXT_sRGB_write_control`：

```cpp
srgbWriteControlSupported = true; // 找到扩展时
```

`StartFrame()`：

```cpp
#if defined(QIYU)
  if (m.srgbWriteControlSupported) {
    glDisable(GL_FRAMEBUFFER_SRGB_EXT);
  }
#endif
```

原因：sRGB swapchain 已经负责 transfer function，应用端不能再开启 framebuffer 自动转换。若扩展不存在，不调用该 GL 枚举，保持运行时默认行为。

## 3. 显示色彩空间

`EnterVR()` 中增加 `XR_FB_color_space` 处理：

1. 检查扩展是否支持。
2. 检查 `xrEnumerateColorSpacesFB` / `xrSetColorSpaceFB` 函数是否可用。
3. 枚举运行时色彩空间。
4. 如果包含 `XR_COLOR_SPACE_REC709_FB`，设置为 REC709。
5. 枚举为空、设置失败或不支持扩展时，保留运行时默认值。

日志前缀统一为 `QIYUCOLOR`，包括扩展状态、枚举结果、每个色彩空间和最终选择。

## 4. 诊断日志

属性：

```text
debug.wolvic.color_diag
```

- Release 默认关闭。
- Debug 默认开启。
- 设置为 `1` 可强制开启。
- 每 120 帧采样一次。

采样内容：

- 绑定当前 eye swapchain FBO。
- 检查 framebuffer completeness。
- 读取 `GL_FRAMEBUFFER_ATTACHMENT_COLOR_ENCODING`。
- 检查 `GL_FRAMEBUFFER_SRGB_EXT` 状态。
- 从 FBO 中心读取 8×8 RGBA 像素。
- 输出平均值、最小值、最大值。

关键日志：

```text
QIYUCOLOR available_swapchain_formats=...
QIYUCOLOR selected_swapchain_format=0x... selection=...
QIYUCOLOR srgb_write_control=supported
QIYUCOLOR swapchain eye=... format=... size=... samples=...
QIYUCOLOR frame=... eye=... color_encoding=... srgb_write=...
QIYUCOLOR rgba_avg=... rgba_min=... rgba_max=...
QIYUCOLOR selection_applied=REC709
```

## 5. 调试属性

```powershell
adb shell setprop debug.wolvic.qiyu.color_format srgb8
adb shell setprop debug.wolvic.qiyu.color_format rgba8
adb shell setprop debug.wolvic.qiyu.color_format rgba16f
adb shell setprop debug.wolvic.qiyu.color_format auto

adb shell setprop debug.wolvic.color_diag 1
adb shell setprop debug.wolvic.color_diag 0
```

修改属性后需要重启 OpenXR 会话/应用，确保 swapchain 重新创建。

## 6. 验证流程

1. 使用 Qiyu 固件和 Qiyu Wolvic 构建。
2. 打开 PM5544 或同类纯色/灰阶测试页。
3. 确认 `QIYUCOLOR selected_swapchain_format` 为 `GL_SRGB8_ALPHA8`。
4. 确认 `srgb_write_control=supported` 且帧日志中 `srgb_write=0`。
5. 确认色彩空间为 REC709，或明确记录运行时不支持。
6. 对比修复前后的 189/130 灰阶映射和镜片照片。
7. 如果指定 `rgba8` 后偏白复现、`srgb8` 后恢复，可进一步确认根因。

## 7. 构建

Qiyu arm64 / Gecko / generic：

```powershell
.\gradlew.bat :app:assembleQiyuArm64GeckoGenericRelease
```

颜色逻辑依赖 `QIYU` 编译宏，其他 flavor 保持原有 swapchain 和 framebuffer 行为。

## 8. 注意事项

- `debug.wolvic.qiyu.color_format` 只用于诊断，正式版应保持 `auto`。
- 不同 Qiyu 固件暴露的 swapchain 格式和色彩空间可能不同，回退分支必须保留。
- `GL_EXT_sRGB_write_control` 不存在时不要强制调用 `GL_FRAMEBUFFER_SRGB_EXT`。
- 诊断采样会 `glReadPixels`，Release 默认关闭，避免性能影响。
- 补丁快照中还包含 GeckoView 协议、输入和生命周期改动；颜色交接只使用 `DeviceDelegateOpenXR.cpp` 的相关 hunk。
