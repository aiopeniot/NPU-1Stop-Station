# 站点导读与贡献指南

NPU 1Stop Station 把分散在各厂商的 NPU 公开资料按**平台 × 知识模块**组织起来。站点左上角可切换平台（默认 Intel），每个平台都有统一的总览页和相同的模块划分，方便横向对比。

## 目录约定

站点导航由目录结构**自动生成**，新增 Markdown 文件并推送到 `master` 后，GitHub Actions 会自动重新构建并发布站点，无需修改任何配置：

| 路径 | 含义 |
|---|---|
| `docs/<模块>/<平台>/*.md` | 某平台、某模块下的文档，如 `docs/optimization/intel/npu-profiling-tools.md` |
| `docs/<模块>/*.md` | 所有平台共享的文档 |
| `docs/*.md` | 关于本站的通用页面（本页、合规声明） |
| `skills/<平台>/<skill>/README.md` | 该平台的 AI Skill |
| `docs/case-studies/<平台>/<项目>/README.md` | 该平台的参考项目 / 实战案例（不同平台的案例各自独立） |

- 模块：`concepts` `specifications` `architectures` `deployment` `model-enablement` `optimization` `scenarios` `case-studies` `faq` `reference`，名称和图标在 `site/data/site.json` 中定义。出现未登记的模块目录时，也会自动显示在导航中。
- 平台：`intel` `amd` `qualcomm` `mediatek` `rockchip`，同样在 `site/data/site.json` 中定义。
- 文档标题取第一个 `# 一级标题`；没有一级标题时根据文件名生成。
- 正文少于约 60 个字符（或只有 `TODO`）的页面会被标记为「建设中」。

## 平台总览数据

平台总览页中的平台矩阵、软件栈、快速上手和官方资源，来自 `site/data/platforms/<平台>.json`，并且全部可以被全站搜索命中。新增平台时，复制 `intel.json` 修改即可。

## 多语言

站点支持中文和英文，右上角「中 | EN」切换。

- 英文版文档放在原文件旁边，命名为 `<文件名>.en.md`，例如 `docs/faq/intel/README.en.md`。中英文两个文件共用同一个页面地址。
- 还没有英文版的页面，在英文模式下显示中文原文，并提示「Translate on GitHub」。本身就是英文写的文档不会出现这个提示。
- 新建页面时请同时建好 `.en.md`（还没写可以先放 `TODO...`），避免后期遗漏。英文版仍是占位时，英文模式会显示已写好的中文原文。
- 每次构建都会检查中英文进度：一种语言已写好、另一种缺失或仍是占位的页面，会在 Actions 构建结果里显示 warning。
- 文档之间的链接请写中文文件名（如 `disclaimer.md`），站点会自动打开当前语言的版本。
- `site/data/` 下 JSON 中的文字可以写成 `{"zh": "...", "en": "..."}`；只写一个字符串表示两种语言相同。

## 发布

推送到 `master` 分支后，GitHub Actions（`.github/workflows/pages.yml`）会自动构建并发布到 GitHub Pages，可在仓库的 Actions 页面查看构建结果。构建脚本位于 `.github/scripts/build_site.py`，仅在 CI 中运行。

## 内容要求

提交内容前请阅读 [公开资料合规声明](disclaimer.md)：所有参数和结论都需要附上公开来源，禁止提交 NDA 资料。
