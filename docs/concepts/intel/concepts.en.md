# Concepts

Abbreviations for the components inside the Intel NPU and what they do. Site-wide terms such as device names, drivers, tools and performance metrics are in the [Glossary](glossary.md).

## Compute units

| Abbreviation | Full name | Description |
|---|---|---|
| NCE | Neural Compute Engine | Runs the core neural network operations such as convolution and matrix multiplication. These operations appear as `NCE` in the compiler IR. |
| DPU | Data Processing Unit | The unit inside the NCE that executes compute tasks. NCE operations run on DPUs and require input data in `NHWC` layout. The NPU is organized into DPU groups (tiles), and the number of tiles varies by platform. |
| MPE | MAC Processing Engine | A processing engine built from MAC arrays; the compute unit inside a DPU. |
| MAC | Multiply-Accumulate | The multiply-accumulate operation (`a × b + c`), the basic operation of neural network compute. |
| MACs | Multiply Accumulate circuits | Multiply-accumulate circuits. Peak compute is usually calculated as `number of MACs × 2 × frequency`, in TOPS. |

## Programmable processors

| Abbreviation | Full name | Description |
|---|---|---|
| SHAVE | Streaming Hybrid Architecture Vector Engine | A programmable vector processor that runs operations the DPU doesn't support (software kernels). See `sw_runtime_kernels` in npu_compiler. |
| DSP | Digital Signal Processor | SHAVE is a programmable processor of this kind. |

## Memory and data movement

| Abbreviation | Full name | Description |
|---|---|---|
| CMX | Connection MatriX / Compute Memory eXchange | On-chip local SRAM (dedicated memory) accessed directly by the DPU and SHAVE. The compiler tiles operations so that each piece of data fits in CMX. |
| DMA | Direct Memory Access | Engines that move data between DDR and the on-chip CMX. While the current tile is being computed, DMA can prefetch the data for the next tile. |
| MMU | Memory Management Unit | Translates NPU device addresses to physical addresses. Its Linux kernel driver counterpart is `ivpu_mmu`. |

## Sources

- [OpenVINO NPU Plugin README](https://github.com/openvinotoolkit/openvino/tree/master/src/plugins/intel_npu): DPU group and DMA engine settings
- [openvinotoolkit/npu_compiler](https://github.com/openvinotoolkit/npu_compiler): how NCE, DPU, SHAVE, CMX and DMA are used in the compiler
- Linux kernel `drivers/accel/ivpu`: MMU
