# 术语表 (Glossary)

全站常用的关键术语：设备、驱动、编译器、推理框架、工具、性能指标与工程实践。NPU 内部组件（NCE、DPU、SHAVE、CMX 等）见 [基础概念](concepts.md)。

## 硬件与驱动

| 术语 | 说明 |
|---|---|
| NPU | Neural Processing Unit。Linux 内核驱动沿用旧名 VPU (Versatile Processing Unit)，模块名 `intel_vpu`，源码目录 `drivers/accel/ivpu`。 |
| KMD | Kernel Mode Driver，内核态驱动 `intel_vpu.ko`。 |
| UMD | User Mode Driver，用户态驱动，实现 Level Zero API（`libze_intel_npu.so`，安装包 `intel-level-zero-npu`）。 |
| Firmware | NPU 固件，安装包 `intel-fw-npu`。 |
| Level Zero | oneAPI 底层设备 API（`ze*`）。OpenVINO NPU Plugin 通过它与 UMD 交互，并通过 graph 扩展提交编译好的模型。 |
| PCI ID | NPU 设备的 PCI Device ID，用于识别 NPU 代际，例如 Meteor Lake 为 `0x7d1d`，Lunar Lake 为 `0x643e`。 |
| TOPS | Tera Operations Per Second，峰值算力指标，通常以 INT8 计。 |

## 编译器与推理框架

| 术语 | 说明 |
|---|---|
| OpenVINO IR | OpenVINO 的模型中间表示（`.xml` 拓扑 + `.bin` 权重），是 NPU Compiler 的输入。 |
| OpenVINO GenAI | OpenVINO 的生成式 AI 管线库，覆盖 LLM、VLM、Whisper、Stable Diffusion 等，在 NPU 上通过 NPU Plugin（NPUW）运行。 |
| NPU Plugin | OpenVINO 中负责 NPU 设备的插件，源码位于 `openvino/src/plugins/intel_npu`。 |
| NPUW | NPU Plugin 内的模型拆分与调度层（`plugin/npuw`），是 LLM 在 NPU 上运行的关键组件。 |
| NPU Compiler | 把 OpenVINO IR 编译成 NPU 可执行 blob 的编译器，开源于 [openvinotoolkit/npu_compiler](https://github.com/openvinotoolkit/npu_compiler)。 |
| Compiler-In-Driver | 编译器随驱动发布（`intel-driver-compiler-npu`，`libnpu_driver_compiler.so`），由 UMD 调用。 |
| Compiler-In-Plugin | 编译器随 OpenVINO 包发布，由 NPU Plugin 直接加载。OpenVINO 2026.0 引入预览，2026.1 起为默认方式，可通过 `ov::intel_npu::compiler_type` 切换。 |
| blob | 编译器输出的、NPU 可直接执行的二进制网络。 |
| IMD | InferenceManagerDemo，在设备上直接运行编译好的 blob 的工具，可以获取推理输出和 profiling 数据，常用于编译器开发与调试。 |
| Driver Cache | 驱动自 v1.5.0 起将编译结果缓存到文件系统，避免重复编译，见环境变量 `ZE_INTEL_NPU_CACHE_DIR`。 |

## 性能指标

| 术语 | 说明 |
|---|---|
| FEIL | First Ever Inference Latency，首次推理的完整耗时：模型编译 + 加载并初始化到设备 + 第一次推理执行。 |
| FIL | First Inference Latency，使用已编译模型时的首次推理耗时：加载并初始化到设备 + 第一次推理执行，不包含编译。 |

FEIL 和 FIL 的差值主要来自模型编译，驱动缓存（`ZE_INTEL_NPU_CACHE_DIR`）和 OpenVINO 模型缓存可以把后续运行从 FEIL 降到 FIL。

## 工程实践

| 术语 | 说明 |
|---|---|
| BKC | Best Known Configuration，经验证的驱动 / 固件 / 编译器 / OpenVINO 版本组合。 |
| BKM | Best Known Method，经验证的最佳实践方法。 |

## 参考来源

- [intel/linux-npu-driver](https://github.com/intel/linux-npu-driver)：docs/overview.md
- [OpenVINO NPU Plugin README](https://github.com/openvinotoolkit/openvino/tree/master/src/plugins/intel_npu)：FEIL / FIL 定义
- [openvinotoolkit/openvino.genai](https://github.com/openvinotoolkit/openvino.genai)
