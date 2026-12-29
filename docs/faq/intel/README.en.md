# FAQ

## How do I check whether a machine has an NPU?

```bash
lspci -nn | grep -iE '7d1d|ad1d|643e|b03e|fd3e|d71d'
ls -l /dev/accel/
```

If a PCI ID matches and a `/dev/accel/accel*` device node exists, the machine has an NPU and the kernel driver is loaded. The PCI ID of each NPU generation is listed in the platform matrix on the overview page.

## OpenVINO's `available_devices` doesn't list the NPU?

Check from the bottom of the stack up:

1. Kernel driver: `lsmod | grep intel_vpu` prints something and `/dev/accel/` has a device node.
2. Permissions: the current user is in the `render` group (`sudo usermod -a -G render $USER`, then log out and back in).
3. User-mode driver: `intel-level-zero-npu` and the other packages from the [linux-npu-driver releases](https://github.com/intel/linux-npu-driver/releases) are installed, along with the Level Zero loader (`libze1`).
4. Versions: the driver, firmware and OpenVINO versions must match. Use the component versions listed on the release page.

## Why is the first run of a model so slow?

On the first run the model has to be compiled into a blob the NPU can execute. Since v1.5.0 the driver caches the compiled result in `~/.cache/ze_intel_npu_cache/`, so later runs are much faster:

| Environment variable | Purpose |
|---|---|
| `ZE_INTEL_NPU_CACHE_DIR` | Cache directory; set it to an empty string `""` to disable the cache |
| `ZE_INTEL_NPU_CACHE_SIZE` | Maximum cache size; older entries are removed LRU-first when it's exceeded (about 1GB by default) |

## How do I turn on driver logs?

```bash
export ZE_INTEL_NPU_LOGLEVEL=INFO          # ERROR | WARNING | INFO
export ZE_INTEL_NPU_LOGMASK=$((1<<4|1<<3|1<<17))  # optional: only show selected log groups
```

Log groups are defined in `umd/vpu_driver/source/utilities/log.hpp` in linux-npu-driver.

## Is the driver library `libze_intel_vpu.so` or `libze_intel_npu.so`?

Since v1.16.0 the driver library is named `libze_intel_npu.so`; the Level Zero loader still accepts the old name. With a Level Zero version older than v1.17.17, keep the old library name.

## Does the NPU compiler come from the driver or from OpenVINO?

Both exist:

- **Compiler-In-Driver**: the compiler ships with the driver package `intel-driver-compiler-npu`.
- **Compiler-In-Plugin**: the compiler ships with OpenVINO. It was introduced as a preview in 2026.0 and has been the default since 2026.1.

You can choose explicitly with `ov::intel_npu::compiler_type`.

## Sources

- [intel/linux-npu-driver](https://github.com/intel/linux-npu-driver): docs/overview.md
- [OpenVINO NPU Plugin README](https://github.com/openvinotoolkit/openvino/tree/master/src/plugins/intel_npu)
