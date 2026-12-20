# CV10 手柄渲染模型资产来源

本文记录 3D Home 画出的手柄外形模型分别从哪里来、怎么核对，以及为什么可以放心随运行时一起分发。

## 一句话结论

三份模型（CF20、6DoF 套件左手、6DoF 套件右手）都是从**华为官方 APK 内嵌的 `libopenxr_monado-full.so`** 中按字节提取出来的官方资产。它们不是本项目手工制作的替代品，而是原厂运行时本来就在用的那几份模型。

## 提取方法与可复现的核对

官方运行时 `libopenxr_monado-full.so` 内嵌了四个 glTF 2.0 二进制文件（binary glTF）。按字节扫描可定位它们的偏移：

| 模型 | 在 so 中的偏移 | 字节数 | SHA-256 |
| --- | --- | --- | --- |
| CF20 手柄（握持点对齐） | 788967 | 182180 | `76e976932c96b7ebc3f844b773e8476dd16777d29e8a5d2a447f332a1a141087` |
| 手机面板 | 971163 | 20908 | `814b0a72b22d77bd13334f663cf0d42cee79101a3db03afca218d9f66a77e626` |
| 6DoF 套件左手柄 | 992087 | 646964 | `1ce06965398904ae90fcc1d62c7e665014153e6e81cc2dc0bf34b5c60a70f934` |
| 6DoF 套件右手柄 | 1639067 | 565956 | `8487df9334181d85b9a49a40521f3104d34387ec408bacc07cf5d4e69ed06b17` |

核对方法是对官方 so 做一次字节查找（`so.find(model_bytes)`），命中即说明该模型完整内嵌在运行时里。这三条断言可在本机直接重跑：

```python
so = open('libopenxr_monado-full.so', 'rb').read()
for p in ['cv20_cf20.glb', 'cv10_kit_left.glb', 'cv10_kit_right.glb']:
    d = open(p, 'rb').read()
    print(p, len(d), so.find(d))
```

本项目实际归档的是前三份中的 CF20 与套件左右两份，手机模型另走程序化生成路径（见下节）。

## 归档位置

模型保存在 Monado 子模块内，随 Git 提交，换机可直接重建：

| 仓库路径 | 对应模型 |
| --- | --- |
| `ports/Monado_CV10/assets/models/cf20/cv20_cf20.glb` | CF20 手柄，182180 字节 |
| `ports/Monado_CV10/assets/models/kit/cv10_kit_left.glb` | 6DoF 套件左手柄，646964 字节 |
| `ports/Monado_CV10/assets/models/kit/cv10_kit_right.glb` | 6DoF 套件右手柄，565956 字节 |

`scripts/build-cv10-apks.ps1` 默认把它们作为 `-Pcv10ControllerModel` 与 `-Pcv10KitControllerModelDir` 传给 CMake，编译期经 `embed_cv10_model.py` 转成 C 数组内嵌进 `libopenxr_monado.so`。需要不含模型的构建时给脚本加 `-NoEmbeddedModels`。

## 为什么原来 3D Home 画不出 CF20

在 rc.18 之前，正式构建脚本**从不传**这两个模型参数，rc.17 构建缓存里的 `XRT_CV10_CONTROLLER_MODEL_FILE` 与 `XRT_CV10_KIT_CONTROLLER_MODEL_DIR` 都是空值，运行时因此拿不到 CF20 资产。

服务端还有一层静默剔除：`oxr_api_render_model.c` 的 `oxr_render_model_sync()` 中，当 `get_model_asset(k).data == NULL` 时会把对应的 observed 状态清零，于是该渲染模型 ID 根本不会出现在 `xrEnumerateInteractionRenderModelIdsEXT` 的结果里，客户端连尝试加载的机会都没有。

手机模型之所以一直正常，是因为 `generate_phone_model.py` 在 CMake 配置期程序化生成 `cv10_phone.glb` 并无条件内嵌，不依赖外部传入的路径。实机日志里只有一条 `OpenXR controller render model loaded: 400 triangles`（手机模型 200 三角形 × 2 节点），正是这一现象的直接证据。

## 与运行时导入路径的关系

官方运行时另外提供一个手动导入入口（首页「更多选项 → 导入已校准的 CF20 手柄模型」）。该路径的校验只接受长度为 182180 字节、SHA-256 为 `76e976932c96b7ebc3f844b773e8476dd16777d29e8a5d2a447f332a1a141087` 的文件——与内嵌的 CF20 文件**逐字节相同**。

两者的模型缓存 ID 也一致：内嵌路径由 `embed_cv10_model.py` 从文件 SHA-256 前 16 字节派生 UUIDv8，得到的 `76 e9 76 93 2c 96 87 eb 83 f8 44 b7 73 e8 47 6d` 与 `cv10_imported_model.h` 中硬编码的 `cf20_uuid` 完全相同。所以内嵌后手动导入入口仍然可用，导入同一文件得到同样的模型。

## 模型规格校验

三份文件都是完整的 binary glTF 2.0（magic `glTF`、version 2、`length` 等于文件大小、含 default scene），没有 `extensionsRequired`，buffers 与 images 的 `uri` 全部是 `data:` 内联数据，没有外部资源依赖。套件左右模型带 PNG 贴图（`left_handle` / `right_handle`），节点名分别为 `Huawei 6DoF left controller` 与 `Huawei 6DoF right controller`，材质名 `LEFT` / `RIGHT`，可据此确认左右归属没有弄反。

三份模型都通过了与 3D Home 客户端完全一致的 glTF 解析路径校验（仓库内 cgltf，`cgltf_validate` 通过、网格可三角化），三角形数分别为 855、742、724。
