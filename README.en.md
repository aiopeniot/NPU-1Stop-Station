# 🚀 Open NPU Hub

[中文](README.md) | English

A one-stop knowledge base for NPU engineering: hardware specs, software stack, deployment, model enablement and performance tuning. Intel NPU comes first; other platforms will follow.

🌐 **Website**: <https://aiopeniot.github.io/NPU-1Stop-Station/> (use the 中 / EN switch in the top bar)

## Intel NPU platforms

| Codename | NPU | Compute (INT8) |
|---|---|---|
| Meteor Lake | NPU 3720 | ~10 - 11.5 TOPS |
| Arrow Lake | NPU 3720 | ~13 TOPS |
| Lunar Lake | NPU 4000 | 40 - 48 TOPS |
| Panther Lake | NPU 5010 | ~50 TOPS |
| Wildcat Lake | NPU 5020 | TBD |
| Nova Lake | NPU 6010 | TBD |

PCI IDs, driver versions and the full software stack are on the website.

## Layout

- `docs/<module>/<platform>/`: concepts, specifications, architectures, deployment, model enablement, optimization (including profiling), scenarios, case studies, FAQ, reference
- `skills/<platform>/`: AI Skills
- English pages sit next to the Chinese ones as `<name>.en.md`; pages without an English version fall back to Chinese.

## Contributing

- Public sources only; see the [disclaimer](docs/disclaimer.en.md).
- Markdown pushed to `master` updates the site automatically; see the [contribution guide](docs/index.en.md) for the directory conventions.
- Report outdated data or other problems in [Issues](../../issues).
