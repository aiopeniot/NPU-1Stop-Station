# 环境变量速查

部署和调试 Intel NPU 时常用的环境变量，按软件栈从下到上分为驱动和 OpenVINO 两层。

## 驱动（Level Zero UMD）

| 变量 | 取值 | 说明 |
|---|---|---|
| `ZE_INTEL_NPU_LOGLEVEL` | `ERROR` / `WARNING` / `INFO` | 开启 UMD 日志 |
| `ZE_INTEL_NPU_LOGMASK` | 位掩码 | `LOGLEVEL=INFO` 时按日志组过滤，组定义见 `umd/vpu_driver/source/utilities/log.hpp` |
| `ZE_INTEL_NPU_CACHE_DIR` | `<path>` 或 `""` | 驱动编译缓存目录，默认 `~/.cache/ze_intel_npu_cache/`；设为空字符串禁用缓存 |
| `ZE_INTEL_NPU_CACHE_SIZE` | `<unsigned>` | 缓存目录容量上限，超出后按 LRU 清理（默认约 1GB） |

## OpenVINO NPU Plugin

NPU Plugin 初始化时会读取下列环境变量，作为对应属性的值。在代码中通过 `core.set_property()` 或 `compile_model()` 显式设置的属性会覆盖环境变量。

| 变量 | 对应属性 | 取值（默认） | 说明 |
|---|---|---|---|
| `OV_NPU_LOG_LEVEL` | `ov::log::level` / `LOG_LEVEL` | `LOG_NONE` / `LOG_ERROR` / `LOG_WARNING` / `LOG_INFO` / `LOG_DEBUG` / `LOG_TRACE`（`LOG_NONE`） | NPU Plugin 日志级别。用环境变量设置时，可以看到插件初始化早期阶段的日志 |
| `IE_NPU_PLATFORM` | `ov::intel_npu::platform` / `NPU_PLATFORM` | `AUTO_DETECT` / `3720` / `4000` / `5010` / `5020` / `6010`（`AUTO_DETECT`） | 编译的目标平台，用于离线编译（机器上没有对应 NPU 时） |
| `IE_NPU_TILES` | `ov::intel_npu::tiles` / `NPU_TILES` | 整数（`-1`，由插件自动选择） | 编译时使用的 NPU Tile 数 |
| `OV_NPU_DEFER_WEIGHTS_LOAD` | `ov::intel_npu::defer_weights_load` / `NPU_DEFER_WEIGHTS_LOAD` | `YES` / `NO`（`NO`） | 把权重加载推迟到创建第一个推理请求时 |

### 进阶 / 调试

下面这些变量对应 NPU Plugin 的内部属性（定义在 `npu_private_properties.hpp`），主要用于调试，可能随版本变化。

| 变量 | 对应属性 | 取值（默认） | 说明 |
|---|---|---|---|
| `OV_NPU_COMPILE_LOG_LEVEL` | `NPU_COMPILE_LOG_LEVEL` | 同 `LOG_LEVEL`（未设置时继承 `LOG_LEVEL`） | 单独控制 NPU 编译器的日志级别，与插件日志互不影响 |
| `IE_NPU_DMA_ENGINES` | `NPU_DMA_ENGINES` | 整数（`-1`） | 执行模型时使用的 DMA 引擎数 |
| `OV_NPU_EXPORT_RAW_BLOB` | `NPU_EXPORT_RAW_BLOB` | 布尔（`false`） | 导出编译好的模型时不写入插件元数据 |
| `OV_NPU_IMPORT_RAW_BLOB` | `NPU_IMPORT_RAW_BLOB` | 布尔（`false`） | 导入编译好的模型时不读取插件元数据 |
| `OV_NPU_DISABLE_VERSION_CHECK` | `NPU_DISABLE_VERSION_CHECK` | 布尔（`false`） | 跳过 blob 版本检查；后续会被 `NPU_IMPORT_RAW_BLOB` 取代 |

## 示例

```bash
# 同时查看驱动和 NPU Plugin 的日志
export ZE_INTEL_NPU_LOGLEVEL=INFO
export OV_NPU_LOG_LEVEL=LOG_INFO

# 在没有 NPU 的机器上为 Lunar Lake (NPU 4000) 离线编译
export IE_NPU_PLATFORM=4000
```

## 参考来源

- [intel/linux-npu-driver](https://github.com/intel/linux-npu-driver)：docs/overview.md
- [OpenVINO NPU Plugin README](https://github.com/openvinotoolkit/openvino/tree/master/src/plugins/intel_npu)：属性说明
- OpenVINO 源码 `src/plugins/intel_npu/src/al/include/intel_npu/config/options.hpp`：属性与环境变量的对应关系；`npu_private_properties.hpp`：内部属性说明
