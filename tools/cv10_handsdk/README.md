# CV10 HandSDK model comparison

`export_om.py` exports the inspected CV10 OM graph to ONNX. It handles both
boolean and integer fused `relu_flag` attributes. The original model has a
boolean flag on `0/Conv2D`; omitting that ReLU changes the detector output.

The model's AIPP has `mean_chn_0=0` and `csc_switch=false`. Its color conversion
`input_bias_0=16` is inactive. The live SNPE adapter resizes Y8 to 480×352 and
normalizes by 255, without subtracting 16.

The scripts require the user's original OM and Qualcomm SNPE SDK; vendor
models and libraries are not included. The exporter additionally requires
NumPy, ONNX and a generated `ge_ir_pb2.py` from Huawei's GE IR schema. Keep
the upstream schema and its license with that external dependency. Set
`CV10_GE_PROTO_DIR` to its directory. The verified export environment is
Python 3.11 with NumPy 1.26.4, ONNX 1.17.0 and protobuf 4.25.8. SNPE 2.17's
Windows converter requires its separate Python 3.8 environment.

```powershell
$env:CV10_GE_PROTO_DIR='F:/HUAWEI_CV10_EVO/.research'
python tools/cv10_handsdk/export_om.py INPUT.om OUTPUT.onnx
```

`hiai_reference_runner.cpp` invokes the HiAI ModelManager API with device type
NPU and writes both raw NCHW FP16 output tensors. Input is exactly two
consecutive 640×480 Y8 planes (614,400 bytes). Output sizes are 47,520 and
11,880 bytes. Compile against the HiAI headers under the Monado submodule's
`src/xrt/targets/openxr_android/src/main/cpp/hiai_compat/include` directory.
NDK r20b's linker accepts the original libraries' older symbol tables.

On the verified P40 Pro+ firmware, use `/system/lib64` first so the frontend
and the firmware's NPU backend match. The runner reserves additional private
object storage because the firmware adds fields to its public SDK classes;
this is a diagnostic for this verified library ABI, not a portable HiAI wrapper.

```sh
LD_LIBRARY_PATH=/system/lib64:. ./hiai_reference_runner MODEL.om INPUT.y8 RESULT
```

The optional fourth argument selects the SNPE compatibility library's DLC
configuration entry point. It still requests DSP/HTP exclusively. Point
`CV10_COMPAT_PATH` to the actual compatibility library:

```sh
CV10_COMPAT_PATH=/absolute/libhiai.so LD_LIBRARY_PATH=. \
  ./hiai_reference_runner MODEL.om INPUT.y8 RESULT MODEL.dlc
```

Compare tensors only after converting SNPE NHWC float outputs to HiAI NCHW
and accounting for FP16 storage. A successful `Load` or `Process` alone is
insufficient to establish model parity. Current HTP INT8 calibration is
provisional; the synthetic comparison still has quantization error. Capture
real model inputs before claiming reliable controller tracking.

Debug runtime builds save only the first three inference inputs per session
as `hiai-input-{0,1,2}.y8` beside the app-private model. Files are replaced
on a subsequent session. Release builds do not capture inputs.
