# Glossary

Key terms used across the site: devices, drivers, compiler, inference framework, tools, performance metrics and engineering practice. Components inside the NPU (NCE, DPU, SHAVE, CMX and so on) are in [Concepts](concepts.md).

## Hardware and drivers

| Term | Description |
|---|---|
| NPU | Neural Processing Unit. The Linux kernel driver keeps the older name VPU (Versatile Processing Unit): module `intel_vpu`, source directory `drivers/accel/ivpu`. |
| KMD | Kernel Mode Driver, the kernel driver `intel_vpu.ko`. |
| UMD | User Mode Driver, which implements the Level Zero API (`libze_intel_npu.so`, package `intel-level-zero-npu`). |
| Firmware | NPU firmware, package `intel-fw-npu`. |
| Level Zero | The low-level oneAPI device API (`ze*`). The OpenVINO NPU Plugin talks to the UMD through it and submits compiled models through the graph extension. |
| PCI ID | The NPU's PCI device ID, which identifies the NPU generation, e.g. `0x7d1d` for Meteor Lake and `0x643e` for Lunar Lake. |
| TOPS | Tera Operations Per Second, a peak compute metric, usually given for INT8. |

## Compiler and inference framework

| Term | Description |
|---|---|
| OpenVINO IR | OpenVINO's model intermediate representation (`.xml` topology + `.bin` weights); the input to the NPU Compiler. |
| OpenVINO GenAI | OpenVINO's generative AI pipeline library, covering LLM, VLM, Whisper, Stable Diffusion and more. On the NPU it runs through the NPU Plugin (NPUW). |
| NPU Plugin | The OpenVINO plugin for NPU devices, source in `openvino/src/plugins/intel_npu`. |
| NPUW | The model partitioning and scheduling layer inside the NPU Plugin (`plugin/npuw`); key to running LLMs on the NPU. |
| NPU Compiler | Compiles OpenVINO IR into blobs the NPU can execute. Open source at [openvinotoolkit/npu_compiler](https://github.com/openvinotoolkit/npu_compiler). |
| Compiler-In-Driver | The compiler ships with the driver (`intel-driver-compiler-npu`, `libnpu_driver_compiler.so`) and is called by the UMD. |
| Compiler-In-Plugin | The compiler ships with OpenVINO and is loaded directly by the NPU Plugin. Introduced as a preview in OpenVINO 2026.0 and the default since 2026.1; switch with `ov::intel_npu::compiler_type`. |
| blob | The binary network produced by the compiler, which the NPU executes directly. |
| IMD | InferenceManagerDemo, a tool that runs a compiled blob directly on the device and collects inference output and profiling data. Commonly used for compiler development and debugging. |
| Driver Cache | Since v1.5.0 the driver caches compiled models on disk to avoid recompiling; see `ZE_INTEL_NPU_CACHE_DIR`. |

## Performance metrics

| Term | Description |
|---|---|
| FEIL | First Ever Inference Latency: total time to run a model for the very first time, i.e. model compilation + loading and initializing it on the device + the first inference. |
| FIL | First Inference Latency: first-inference time for a pre-compiled model, i.e. loading and initializing it on the device + the first inference, without compilation. |

The difference between FEIL and FIL is mostly model compilation. The driver cache (`ZE_INTEL_NPU_CACHE_DIR`) and the OpenVINO model cache bring later runs down from FEIL to FIL.

## Engineering practice

| Term | Description |
|---|---|
| BKC | Best Known Configuration: a validated combination of driver, firmware, compiler and OpenVINO versions. |
| BKM | Best Known Method: a validated best practice. |

## Sources

- [intel/linux-npu-driver](https://github.com/intel/linux-npu-driver): docs/overview.md
- [OpenVINO NPU Plugin README](https://github.com/openvinotoolkit/openvino/tree/master/src/plugins/intel_npu): FEIL / FIL definitions
- [openvinotoolkit/openvino.genai](https://github.com/openvinotoolkit/openvino.genai)
