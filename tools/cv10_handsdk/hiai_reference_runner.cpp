#include "HiAiModelManagerService.h"
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <dlfcn.h>
#include <fstream>
#include <iterator>
#include <memory>
#include <new>
#include <string>
#include <vector>
#include <unistd.h>

static std::vector<char> read_file(const char *path)
{
    std::ifstream stream(path, std::ios::binary);
    if (!stream) { std::fprintf(stderr, "Cannot read %s\n", path); std::exit(2); }
    return {std::istreambuf_iterator<char>(stream), std::istreambuf_iterator<char>()};
}

// Firmware adds private fields to the public SDK classes without changing their
// exported constructors. Reserve room for those fields when using the firmware
// runtime as well as the APK runtime. Destruction still belongs to that runtime.
template<class T, class... Args> static std::shared_ptr<T> make_runtime_object(Args&&... args)
{
    void *storage = ::operator new(4096);
    std::memset(storage, 0, 4096);
    T *object = new (storage) T(std::forward<Args>(args)...);
    return std::shared_ptr<T>(object, [](T *value) { value->~T(); ::operator delete(value); });
}

int main(int argc, char **argv)
{
    if (argc != 4 && argc != 5) {
        std::fprintf(stderr, "usage: hiai_reference_runner MODEL.om INPUT.y8 OUTPUT_PREFIX [HTP.dlc]\n");
        return 2;
    }
    setvbuf(stdout, nullptr, _IONBF, 0);
    std::printf("Reference process pid=%d\n", getpid());
    if (argc == 5) {
        auto set_path = reinterpret_cast<void (*)(const char *, const char *)>(
            dlsym(RTLD_DEFAULT, "cv10_hiai_compat_set_dlc_path"));
        if (!set_path) { std::fprintf(stderr, "SNPE adapter entry point missing\n"); return 3; }
        const char *lib_path = std::getenv("CV10_COMPAT_PATH");
        if (!lib_path) return 3;
        set_path(argv[4], lib_path);
    }
    auto client = make_runtime_object<hiai::AiModelMngerClient>();
    int status = client->Init(nullptr);
    std::printf("Init status=%d version=%s\n", status, client->GetVersion());
    if (status) return 4;
    auto model = read_file(argv[1]);
    auto desc = make_runtime_object<hiai::AiModelDescription>("cv10_reference.om", 1, 0, 0, 0);
    status = desc->SetModelBuffer(model.data(), static_cast<uint32_t>(model.size()));
    if (status) return 5;
    bool compatible = false;
    status = client->CheckModelCompatibility(*desc, compatible);
    std::printf("Compatibility status=%d compatible=%d\n", status, compatible);
    std::vector<std::shared_ptr<hiai::AiModelDescription>> descriptions{desc};
    status = client->Load(descriptions);
    std::printf("Load status=%d device=NPU model_bytes=%zu\n", status, model.size());
    if (status) return 6;
    std::vector<hiai::TensorDimension> input_dims, output_dims;
    status = client->GetModelIOTensorDim(desc->GetName(), input_dims, output_dims);
    std::printf("GetDims status=%d inputs=%zu outputs=%zu\n", status, input_dims.size(), output_dims.size());
    if (status || input_dims.size() != 1 || output_dims.size() != 2) return 7;
    auto source = read_file(argv[2]);
    std::vector<std::shared_ptr<hiai::AiTensor>> inputs, outputs;
    auto input = make_runtime_object<hiai::AiTensor>();
    status = input->Init(2, 480, 640, hiai::AiTensorImage_YUV400_U8);
    std::printf("Input status=%d bytes=%u file_bytes=%zu\n", status, input->GetSize(), source.size());
    if (status || input->GetSize() != source.size()) return 8;
    std::memcpy(input->GetBuffer(), source.data(), source.size());
    inputs.push_back(input);
    for (auto &dim : output_dims) {
        auto output = make_runtime_object<hiai::AiTensor>();
        status = output->Init(&dim, hiai::HIAI_DATATYPE_FLOAT16);
        std::printf("Output status=%d shape=%u,%u,%u,%u bytes=%u\n", status, dim.GetNumber(),
                    dim.GetChannel(), dim.GetHeight(), dim.GetWidth(), output->GetSize());
        if (status) return 9;
        outputs.push_back(output);
    }
    hiai::AiContext context;
    context.AddPara("model_name", desc->GetName());
    int32_t stamp = 0;
    auto start = std::chrono::steady_clock::now();
    status = client->Process(context, inputs, outputs, 1000, stamp);
    double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - start).count();
    std::printf("Process status=%d stamp=%d elapsed_ms=%.3f\n", status, stamp, ms);
    if (status) return 10;
    for (size_t i = 0; i < outputs.size(); ++i) {
        std::string path = std::string(argv[3]) + ".output" + std::to_string(i) + ".fp16";
        std::ofstream out(path, std::ios::binary);
        out.write(static_cast<const char *>(outputs[i]->GetBuffer()), outputs[i]->GetSize());
        if (!out) return 11;
        std::printf("Wrote %s bytes=%u\n", path.c_str(), outputs[i]->GetSize());
    }
    outputs.clear(); inputs.clear();
    status = client->UnLoadModel();
    std::printf("Unload status=%d\n", status);
    return status ? 12 : 0;
}
