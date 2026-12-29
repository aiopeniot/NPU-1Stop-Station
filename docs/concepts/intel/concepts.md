# 基础概念 (Concepts)

Intel NPU 硬件、软件与性能分析中常见的缩写。

## 设备名称

| 缩写 | 全称 | 说明 |
|---|---|---|
| NPU | Neural Processing Unit | 神经处理单元，集成在 Intel Core Ultra 处理器中的 AI 推理加速器。 |
| VPU | Versatile Processing Unit | NPU 的旧称。Linux 内核驱动仍沿用这个名字（模块 `intel_vpu`，目录 `drivers/accel/ivpu`）。 |

## 硬件单元

| 缩写 | 全称 | 说明 |
|---|---|---|
| NCE | Neural Compute Engine | 神经计算引擎，负责卷积、矩阵乘等核心神经网络运算。编译器 IR 中这类操作以 `NCE` 表示。 |
| DPU | Data Processing Unit | NCE 中执行计算任务的单元，NCE 操作在 DPU 上运行，输入数据要求 `NHWC` 布局。NPU 按 DPU Group（Tile）组织，不同平台的 Tile 数不同。 |
| MPE | MAC Processing Engine | 由 MAC 阵列组成的处理引擎，是 DPU 内部的计算单元。 |
| MAC | Multiply-Accumulate | 乘加运算（`a × b + c`），神经网络计算的基本操作。 |
| MACs | Multiply Accumulate circuits | 乘加电路。峰值算力通常按 `MAC 数量 × 2 × 频率` 计算，单位 TOPS。 |
| SHAVE | Streaming Hybrid Architecture Vector Engine | 可编程向量处理器，执行 DPU 不支持的算子（软件 kernel），源码见 npu_compiler 的 `sw_runtime_kernels`。 |
| DSP | Digital Signal Processor | 数字信号处理器。SHAVE 属于这类可编程处理器。 |
| DMA | Direct Memory Access | 直接内存访问引擎，负责在 DDR 与片上 CMX 之间搬运数据。计算当前 Tile 时，DMA 可以同时预取下一个 Tile 的数据。 |
| CMX | Connection MatriX / Compute Memory eXchange | 片上本地 SRAM（专用存储），DPU 和 SHAVE 直接访问。编译器会对算子做切分（tiling），让每块数据都能放进 CMX。 |
| MMU | Memory Management Unit | 内存管理单元，负责 NPU 设备地址到物理地址的转换。Linux 内核驱动中对应 `ivpu_mmu`。 |

## 软件与工具

| 缩写 | 全称 | 说明 |
|---|---|---|
| UMD | User Mode Driver | 用户态驱动，实现 Level Zero API（`libze_intel_npu.so`）。 |
| IMD | InferenceManagerDemo | 在设备上直接运行编译好的 blob 的工具，可以获取推理输出和 profiling 数据，常用于编译器开发与调试。 |

## 性能指标

| 缩写 | 全称 | 说明 |
|---|---|---|
| FEIL | First Ever Inference Latency | 首次推理的完整耗时：模型编译 + 加载并初始化到设备 + 第一次推理执行。 |
| FIL | First Inference Latency | 使用已编译模型时的首次推理耗时：加载并初始化到设备 + 第一次推理执行，不包含编译。 |

FEIL 和 FIL 的差值主要来自模型编译，驱动缓存（`ZE_INTEL_NPU_CACHE_DIR`）和 OpenVINO 模型缓存可以把后续运行从 FEIL 降到 FIL。更多术语见 [术语表](glossary.md)。

## 参考来源

- [OpenVINO NPU Plugin README](https://github.com/openvinotoolkit/openvino/tree/master/src/plugins/intel_npu)：FEIL / FIL 定义，DPU Group 与 DMA Engine 配置
- [openvinotoolkit/npu_compiler](https://github.com/openvinotoolkit/npu_compiler)：NCE、DPU、SHAVE、CMX、DMA 在编译器中的用法
- [intel/linux-npu-driver](https://github.com/intel/linux-npu-driver)、Linux 内核 `drivers/accel/ivpu`：UMD、VPU、MMU
