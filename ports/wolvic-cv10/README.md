# Wolvic CV10

在上游 [igalia/wolvic](https://github.com/igalia/wolvic) 基础上适配 CV10（通用 Android + Monado CV10 运行时）的浏览器分支。完整源码克隆位于本仓库根目录之外的 `ports/Wolvic_CV10`（本地工作克隆，不纳入本仓库跟踪），分支 `cv10/upstream-main`，当前 HEAD `fadf763f1`。本目录只保存该分支相对上游基线的全部差异补丁 `cv10.patch` 和构建说明。

补丁基线为上游 `main` 与 CV10 分支的合并基点 `5e1069df8bb7e13ec029636ef3b3ab763e479ae1`，共 30 个文件。内容包括：AOSP 平台的 CV10 手机/CF20 控制器配置、Oculus Touch 交互配置建议与主动映射的控制器类型上报、Touch 控制器模型资源、握持/瞄准位姿初始对齐、WebXR 输入源与 GeckoView 协议适配等。

## 源码与构建

在干净的上游克隆上重现：

```powershell
git clone https://github.com/igalia/wolvic.git $source
git -C $source checkout --detach 5e1069df8bb7e13ec029636ef3b3ab763e479ae1
git -C $source submodule update --init --recursive
git -C $source apply --check <本目录>/cv10.patch
git -C $source apply <本目录>/cv10.patch
& "$source/gradlew.bat" -p $source :app:assembleAospArm64GeckoGenericRelease
```

使用 JDK 17 与 Android SDK（Platform 35、Build Tools 36.0.0）。输出为 `app/build/outputs/apk/aospArm64GeckoGeneric/release/Wolvic-aosp-arm64-gecko-generic-release-unsigned.apk`；用 `zipalign -P 16 -f 4` 对齐后用自己的 release 密钥 `apksigner sign` 签名。覆盖安装已有运行时配套的 Wolvic 时需与已装签名一致。许可证沿用上游 Wolvic 源码。

已签名的当前构建见本地发布包 `Wolvic-aosp-arm64-gecko-generic-release-signed.apk`（签名 `CN=CV10 Local Release`，SHA-256 见 [APK 归档](../../docs/apk-archive.md)）。
