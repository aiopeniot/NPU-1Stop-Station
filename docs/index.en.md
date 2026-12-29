# Site Guide and Contributing

NPU 1Stop Station organizes public NPU material from different vendors by **platform × knowledge module**. Switch platforms in the top-left corner (Intel by default). Every platform has the same overview page and module layout, which makes them easy to compare.

## Directory conventions

The site navigation is **generated from the directory structure**. Add a Markdown file and push it to `master`, and GitHub Actions rebuilds and publishes the site. No configuration changes are needed.

| Path | Meaning |
|---|---|
| `docs/<module>/<platform>/*.md` | A doc for one platform and module, e.g. `docs/optimization/intel/npu-profiling-tools.md` |
| `docs/<module>/*.md` | A doc shared by all platforms |
| `docs/*.md` | Site-wide pages (this page, the compliance statement) |
| `skills/<platform>/<skill>/README.md` | An AI skill for that platform |
| `docs/case-studies/<platform>/<project>/README.md` | A reference project or case study for that platform (each platform has its own) |

- Modules: `concepts` `specifications` `architectures` `deployment` `model-enablement` `optimization` `scenarios` `case-studies` `faq` `reference`. Their names and icons are defined in `site/data/site.json`. Module directories that aren't listed there still show up in the navigation.
- Platforms: `intel` `amd` `qualcomm` `mediatek` `rockchip`, also defined in `site/data/site.json`.
- A doc's title is its first `# heading`. Without one, the title is generated from the file name.
- Pages with less than about 60 characters of text (or only `TODO`) are marked as "In progress".

## Platform overview data

The platform matrix, software stack, quick start and official resources on the overview page come from `site/data/platforms/<platform>.json`, and all of it is searchable. To add a platform, copy `intel.json` and edit it.

## Languages

The site is available in Chinese and English. Switch with "中 | EN" in the top-right corner.

- Put the English version of a doc next to the original as `<name>.en.md`, e.g. `docs/faq/intel/README.en.md`. Both files share the same page URL.
- Pages without an English version show the Chinese original in English mode, with a "Translate on GitHub" prompt. Docs that are already written in English don't show the prompt.
- When you add a page, create its `.en.md` at the same time (a `TODO...` placeholder is fine) so it isn't forgotten later. While the English file is still a placeholder, English mode shows the finished Chinese original.
- Every build checks translation progress. Pages written in one language but missing or still a placeholder in the other show up as warnings on the Actions run.
- Link between docs using the Chinese file name (e.g. `disclaimer.md`). The site opens the version in the reader's language.
- Text in the JSON files under `site/data/` can be written as `{"zh": "...", "en": "..."}`. A plain string means both languages are the same.

## Publishing

On every push to `master`, GitHub Actions (`.github/workflows/pages.yml`) builds the site and publishes it to GitHub Pages. You can follow the build on the repository's Actions page. The build script is `.github/scripts/build_site.py` and only runs in CI.

## Content rules

Before contributing, read the [Public Information & Compliance Statement](disclaimer.md): every parameter and conclusion needs a public source, and NDA material must never be submitted.
