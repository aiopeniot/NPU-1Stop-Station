# 常见问题 (FAQ)

## 如何确认机器上有 NPU？

```bash
lspci -nn | grep -iE '7d1d|ad1d|643e|b03e|fd3e|d71d'
ls -l /dev/accel/
```

能匹配到 PCI ID，并且存在 `/dev/accel/accel*` 设备节点，就说明有 NPU 且内核驱动已加载。各代 NPU 的 PCI ID 见平台总览的「平台矩阵」。

## OpenVINO 的 `available_devices` 里没有 NPU？

按从底层到上层的顺序排查：

1. 内核驱动：`lsmod | grep intel_vpu` 有输出，`/dev/accel/` 下有设备节点。
2. 设备权限：当前用户在 `render` 组中（`sudo usermod -a -G render $USER`，重新登录后生效）。
3. 用户态驱动：已从 [linux-npu-driver Release](https://github.com/intel/linux-npu-driver/releases) 安装 `intel-level-zero-npu` 等包，以及 Level Zero loader（`libze1`）。
4. 版本组合：驱动、固件和 OpenVINO 的版本需要相互匹配，参考 Release 页面给出的组件版本。

## 模型第一次运行特别慢？

第一次运行时需要把模型编译成 NPU 可执行的 blob。驱动从 v1.5.0 起会把编译结果缓存在 `~/.cache/ze_intel_npu_cache/`，之后再次运行会快很多：

| 环境变量 | 作用 |
|---|---|
| `ZE_INTEL_NPU_CACHE_DIR` | 缓存目录；设为空字符串 `""` 表示禁用缓存 |
| `ZE_INTEL_NPU_CACHE_SIZE` | 缓存容量上限，超出后按 LRU 清理（默认约 1GB） |

## 如何打开驱动日志？

```bash
export ZE_INTEL_NPU_LOGLEVEL=INFO          # ERROR | WARNING | INFO
export ZE_INTEL_NPU_LOGMASK=$((1<<4|1<<3|1<<17))  # 可选：只看指定日志组
```

日志组的定义见 linux-npu-driver 中的 `umd/vpu_driver/source/utilities/log.hpp`。

## 驱动库是 `libze_intel_vpu.so` 还是 `libze_intel_npu.so`？

驱动从 v1.16.0 起把库名改成了 `libze_intel_npu.so`，Level Zero loader 仍兼容旧名。如果使用的 Level Zero 版本低于 v1.17.17，需要保留旧库名。

## NPU 编译器用的是驱动里的，还是 OpenVINO 里的？

两种都有：

- **Compiler-In-Driver**：编译器随驱动包 `intel-driver-compiler-npu` 发布。
- **Compiler-In-Plugin**：编译器随 OpenVINO 发布。2026.0 版本作为预览引入，从 2026.1 起成为默认方式。

可以通过 `ov::intel_npu::compiler_type` 手动指定。

## 参考来源

- [intel/linux-npu-driver](https://github.com/intel/linux-npu-driver)：docs/overview.md
- [OpenVINO NPU Plugin README](https://github.com/openvinotoolkit/openvino/tree/master/src/plugins/intel_npu)
