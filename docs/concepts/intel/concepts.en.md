# Concepts

Common abbreviations in Intel NPU hardware, software and performance analysis.

## Device names

| Abbreviation | Full name | Description |
|---|---|---|
| NPU | Neural Processing Unit | The AI inference accelerator integrated in Intel Core Ultra processors. |
| VPU | Versatile Processing Unit | The former name of the NPU. The Linux kernel driver still uses it (module `intel_vpu`, directory `drivers/accel/ivpu`). |

## Hardware units

| Abbreviation | Full name | Description |
|---|---|---|
| NCE | Neural Compute Engine | Runs the core neural network operations such as convolution and matrix multiplication. These operations appear as `NCE` in the compiler IR. |
| DPU | Data Processing Unit | The unit inside the NCE that executes compute tasks. NCE operations run on DPUs and require input data in `NHWC` layout. The NPU is organized into DPU groups (tiles), and the number of tiles varies by platform. |
| MPE | MAC Processing Engine | A processing engine built from MAC arrays; the compute unit inside a DPU. |
| MAC | Multiply-Accumulate | The multiply-accumulate operation (`a × b + c`), the basic operation of neural network compute. |
| MACs | Multiply Accumulate circuits | Multiply-accumulate circuits. Peak compute is usually calculated as `number of MACs × 2 × frequency`, in TOPS. |
| SHAVE | Streaming Hybrid Architecture Vector Engine | A programmable vector processor that runs operations the DPU doesn't support (software kernels). See `sw_runtime_kernels` in npu_compiler. |
| DSP | Digital Signal Processor | SHAVE is a programmable processor of this kind. |
| DMA | Direct Memory Access | Engines that move data between DDR and the on-chip CMX. While the current tile is being computed, DMA can prefetch the data for the next tile. |
| CMX | Connection MatriX / Compute Memory eXchange | On-chip local SRAM (dedicated memory) accessed directly by the DPU and SHAVE. The compiler tiles operations so that each piece of data fits in CMX. |
| MMU | Memory Management Unit | Translates NPU device addresses to physical addresses. Its Linux kernel driver counterpart is `ivpu_mmu`. |

## Software and tools

| Abbreviation | Full name | Description |
|---|---|---|
| UMD | User Mode Driver | The user-mode driver that implements the Level Zero API (`libze_intel_npu.so`). |
| IMD | InferenceManagerDemo | A tool that runs a compiled blob directly on the device and collects inference output and profiling data. Commonly used for compiler development and debugging. |

## Performance metrics

| Abbreviation | Full name | Description |
|---|---|---|
| FEIL | First Ever Inference Latency | Total time to run a model for the very first time: model compilation + loading and initializing it on the device + the first inference. |
| FIL | First Inference Latency | First-inference time for a pre-compiled model: loading and initializing it on the device + the first inference, without compilation. |

The difference between FEIL and FIL is mostly model compilation. The driver cache (`ZE_INTEL_NPU_CACHE_DIR`) and the OpenVINO model cache bring later runs down from FEIL to FIL. For more terms, see the [Glossary](glossary.md).

## Sources

- [OpenVINO NPU Plugin README](https://github.com/openvinotoolkit/openvino/tree/master/src/plugins/intel_npu): FEIL / FIL definitions, DPU group and DMA engine settings
- [openvinotoolkit/npu_compiler](https://github.com/openvinotoolkit/npu_compiler): how NCE, DPU, SHAVE, CMX and DMA are used in the compiler
- [intel/linux-npu-driver](https://github.com/intel/linux-npu-driver) and the Linux kernel `drivers/accel/ivpu`: UMD, VPU, MMU
