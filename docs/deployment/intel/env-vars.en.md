# Environment Variables

Environment variables commonly used when deploying and debugging the Intel NPU, grouped from the bottom of the stack up: driver, then OpenVINO.

## Driver (Level Zero UMD)

| Variable | Values | Description |
|---|---|---|
| `ZE_INTEL_NPU_LOGLEVEL` | `ERROR` / `WARNING` / `INFO` | Turns on UMD logging |
| `ZE_INTEL_NPU_LOGMASK` | bit mask | With `LOGLEVEL=INFO`, filters by log group; groups are defined in `umd/vpu_driver/source/utilities/log.hpp` |
| `ZE_INTEL_NPU_CACHE_DIR` | `<path>` or `""` | Driver compilation cache directory, `~/.cache/ze_intel_npu_cache/` by default; an empty string disables the cache |
| `ZE_INTEL_NPU_CACHE_SIZE` | `<unsigned>` | Maximum cache size; entries are removed LRU-first when it's exceeded (about 1GB by default) |

## OpenVINO NPU Plugin

The NPU Plugin reads these variables at initialization and uses them as the values of the matching properties. Properties set explicitly in code with `core.set_property()` or `compile_model()` override the environment variables.

| Variable | Property | Values (default) | Description |
|---|---|---|---|
| `OV_NPU_LOG_LEVEL` | `ov::log::level` / `LOG_LEVEL` | `LOG_NONE` / `LOG_ERROR` / `LOG_WARNING` / `LOG_INFO` / `LOG_DEBUG` / `LOG_TRACE` (`LOG_NONE`) | NPU Plugin log level. Setting it through the environment also shows logs from early plugin initialization |
| `IE_NPU_PLATFORM` | `ov::intel_npu::platform` / `NPU_PLATFORM` | `AUTO_DETECT` / `3720` / `4000` / `5010` / `5020` / `6010` (`AUTO_DETECT`) | Target platform for compilation; used for offline compilation (when the machine doesn't have that NPU) |
| `IE_NPU_TILES` | `ov::intel_npu::tiles` / `NPU_TILES` | integer (`-1`, chosen by the plugin) | Number of NPU tiles to compile for |
| `OV_NPU_DEFER_WEIGHTS_LOAD` | `ov::intel_npu::defer_weights_load` / `NPU_DEFER_WEIGHTS_LOAD` | `YES` / `NO` (`NO`) | Delays loading weights until the first inference request is created |

### Advanced / debugging

These variables map to internal NPU Plugin properties (defined in `npu_private_properties.hpp`). They're mainly for debugging and may change between versions.

| Variable | Property | Values (default) | Description |
|---|---|---|---|
| `OV_NPU_COMPILE_LOG_LEVEL` | `NPU_COMPILE_LOG_LEVEL` | same as `LOG_LEVEL` (inherits `LOG_LEVEL` when unset) | Controls the NPU compiler's log level separately from the plugin's |
| `IE_NPU_DMA_ENGINES` | `NPU_DMA_ENGINES` | integer (`-1`) | Number of DMA engines used to run the model |
| `OV_NPU_EXPORT_RAW_BLOB` | `NPU_EXPORT_RAW_BLOB` | boolean (`false`) | Don't write plugin metadata when exporting a compiled model |
| `OV_NPU_IMPORT_RAW_BLOB` | `NPU_IMPORT_RAW_BLOB` | boolean (`false`) | Don't read plugin metadata when importing a compiled model |
| `OV_NPU_DISABLE_VERSION_CHECK` | `NPU_DISABLE_VERSION_CHECK` | boolean (`false`) | Skip the blob version check; will be replaced by `NPU_IMPORT_RAW_BLOB` |

## Examples

```bash
# show both driver and NPU Plugin logs
export ZE_INTEL_NPU_LOGLEVEL=INFO
export OV_NPU_LOG_LEVEL=LOG_INFO

# compile offline for Lunar Lake (NPU 4000) on a machine without an NPU
export IE_NPU_PLATFORM=4000
```

## Sources

- [intel/linux-npu-driver](https://github.com/intel/linux-npu-driver): docs/overview.md
- [OpenVINO NPU Plugin README](https://github.com/openvinotoolkit/openvino/tree/master/src/plugins/intel_npu): property descriptions
- OpenVINO source `src/plugins/intel_npu/src/al/include/intel_npu/config/options.hpp`: property-to-environment-variable mapping; `npu_private_properties.hpp`: internal property descriptions
