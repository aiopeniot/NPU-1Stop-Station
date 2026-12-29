#!/usr/bin/env python3
"""Build the GitHub Pages site for NPU-1Stop-Station.

Scans the markdown knowledge base and produces a static site in ``_site/``:

    _site/
      index.html, assets/, data/          <- copied from site/
      content/<repo-relative path>.md     <- raw markdown, rendered in the browser
      data/manifest.json                  <- navigation: every doc with platform/module/title
      data/search-index.json              <- plain text per doc for client-side search

Directory conventions (see docs/index.md):
    docs/<module>/<vendor>/**.md   -> platform-specific doc
    docs/<module>/*.md             -> doc shared by every platform
    docs/*.md                      -> "about" pages (shared)
    skills/<vendor>/**.md          -> module "skills" of that platform

Languages: "<name>.md" is the Chinese original, "<name>.en.md" next to it is the
English version. Both are grouped under one doc id (the ".md" path), so URLs stay
the same when the reader switches language.

Run by .github/workflows/pages.yml on every push; no local setup is needed.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # repo root (this file lives in .github/scripts/)
SITE_SRC = ROOT / "site"
OUT = ROOT / "_site"
CONTENT_DIRS = ("docs", "skills")
MAX_INDEX_CHARS = 30000
STUB_MIN_CHARS = 60  # docs with less real text than this are flagged "建设中"
LANGS = ("zh", "en")
CJK = re.compile(r"[\u3400-\u9fff]")


def load_site_config() -> dict:
    return json.loads((SITE_SRC / "data" / "site.json").read_text(encoding="utf-8"))


def localized(value, lang: str) -> str:
    """site.json strings are either plain or {"zh": ..., "en": ...}."""
    if isinstance(value, dict):
        return value.get(lang) or value.get("zh") or next(iter(value.values()), "")
    return value


def split_lang(rel: Path) -> tuple[Path, str]:
    """docs/a/b.en.md -> (docs/a/b.md, "en"); docs/a/b.md -> (docs/a/b.md, "zh")."""
    if rel.name.lower().endswith(".en.md"):
        return rel.with_name(rel.name[: -len(".en.md")] + ".md"), "en"
    return rel, "zh"


def pretty_name(name: str) -> str:
    name = re.sub(r"\.md$", "", name, flags=re.I)
    return re.sub(r"[-_]+", " ", name).strip().title()


def strip_markdown(md: str) -> str:
    text = re.sub(r"<!--.*?-->", " ", md, flags=re.S)
    text = re.sub(r"```[^\n]*\n", "\n", text)  # keep code body, drop fence lines
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"^\s{0,3}(#{1,6}|>|[-*+]|\d+\.)\s+", "", text, flags=re.M)
    text = re.sub(r"[`*|]+", " ", text)  # keep "_" so identifiers like OV_NPU_LOG_LEVEL stay searchable
    text = re.sub(r"^\s*:?-{3,}:?\s*$", " ", text, flags=re.M)
    return re.sub(r"\s+", " ", text).strip()


def headings_of(md: str) -> list[tuple[int, str]]:
    body = re.sub(r"```.*?```", "", md, flags=re.S)
    out = []
    for m in re.finditer(r"^(#{1,4})\s+(.+?)\s*#*\s*$", body, flags=re.M):
        out.append((len(m.group(1)), strip_markdown(m.group(2))))
    return out


def is_stub(md: str) -> bool:
    body = re.sub(r"^\s{0,3}#{1,6}\s+.*$", "", md, flags=re.M)
    text = strip_markdown(body)
    text = re.sub(r"\bTODO\b\.*", "", text, flags=re.I).strip()
    return len(text) < STUB_MIN_CHARS


def git_dates() -> dict[str, str]:
    """Map repo-relative path -> last commit date (YYYY-MM-DD). Empty if git is unavailable."""
    try:
        log = subprocess.run(
            ["git", "log", "--name-only", "--format=@@%cs", "--", *CONTENT_DIRS],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return {}
    dates: dict[str, str] = {}
    current = ""
    for line in log.splitlines():
        if line.startswith("@@"):
            current = line[2:]
        elif line.strip() and line not in dates:
            dates[line] = current
    return dates


def classify(rel: Path, platform_ids: set[str]) -> tuple[str | None, str] | None:
    """Return (platform or None for shared, module) for a repo-relative markdown path."""
    parts = rel.parts
    top = parts[0]
    if top == "docs":
        if len(parts) == 2:
            return None, "about"
        module = parts[1]
        if len(parts) >= 4 and parts[2] in platform_ids:
            return parts[2], module
        return None, module
    if top == "skills":
        if len(parts) >= 3 and parts[1] in platform_ids:
            return parts[1], "skills"
        return None, "skills"
    return None


def h1_of(heads: list[tuple[int, str]]) -> str | None:
    return next((text for level, text in heads if level == 1 and text), None)


def auto_title(base: Path, platform: str | None, module: dict | None, module_id: str) -> dict[str, str]:
    """Title used when a doc has no "# H1", per language."""
    if base.name.lower() in ("readme.md", "readmd.md", "index.md"):
        if platform and base.parent.name == platform:
            return {
                "zh": f"{localized(module['title'], 'zh') if module else pretty_name(module_id)} · 总览",
                "en": f"{localized(module['title'], 'en') if module else pretty_name(module_id)} · Overview",
            }
        name = pretty_name(base.parent.name)
    else:
        name = pretty_name(base.name)
    return {"zh": name, "en": name}


def sort_key(doc: dict) -> tuple:
    name = Path(doc["id"]).name.lower()
    return (doc["module"], 0 if name in ("readme.md", "readmd.md", "index.md") else 1, doc["id"].count("/"), doc["id"])


def build() -> None:
    cfg = load_site_config()
    platform_ids = {p["id"] for p in cfg["platforms"]}
    modules = {m["id"]: m for m in cfg["modules"]}

    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SITE_SRC, OUT)
    (OUT / ".nojekyll").write_text("", encoding="utf-8")

    dates = git_dates()
    docs: dict[str, dict] = {}
    index: dict[str, str] = {}
    for top in CONTENT_DIRS:
        src = ROOT / top
        if not src.is_dir():
            continue
        shutil.copytree(src, OUT / "content" / top)
        for path in sorted(src.rglob("*.md")):
            rel = path.relative_to(ROOT)
            base, lang = split_lang(rel)
            where = classify(base, platform_ids)
            if where is None:
                continue
            md = path.read_text(encoding="utf-8", errors="replace")
            heads = headings_of(md)
            file = rel.as_posix()
            doc = docs.setdefault(base.as_posix(), {
                "id": base.as_posix(),
                "platform": where[0],
                "module": where[1],
                "autoTitle": auto_title(base, where[0], modules.get(where[1]), where[1]),
                "variants": {},
            })
            doc["variants"][lang] = {
                "file": file,
                "title": h1_of(heads),
                "headings": [h for lvl, h in heads if lvl in (2, 3)][:40],
                "stub": is_stub(md),
                "updated": dates.get(file, ""),
                "cjk": bool(CJK.search(md)),  # a "zh" file without Chinese text is readable in English mode
            }
            index[file] = strip_markdown(md)[:MAX_INDEX_CHARS]

    doc_list = sorted(docs.values(), key=sort_key)
    manifest = {"generated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "docs": doc_list}
    (OUT / "data" / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "data" / "search-index.json").write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")

    translated = sum("en" in d["variants"] for d in doc_list)
    stubs = sum(all(v["stub"] for v in d["variants"].values()) for d in doc_list)
    print(f"Built {OUT.relative_to(ROOT)}/ : {len(doc_list)} docs ({len(doc_list) - stubs} written, {stubs} stubs, {translated} with English version)")
    report_translation_gaps(doc_list)


def report_translation_gaps(doc_list: list[dict]) -> None:
    """Flag pages whose two language versions are out of step (one written, the other missing or a placeholder).

    In GitHub Actions the lines become ::warning:: annotations on the run summary.
    """
    gaps = []
    for d in doc_list:
        zh, en = d["variants"].get("zh"), d["variants"].get("en")
        if zh and not zh["stub"] and zh["cjk"] and (not en or en["stub"]):
            gaps.append((zh["file"], f"English version missing or unfinished: add/complete {d['id'][:-3]}.en.md"))
        elif en and not en["stub"] and zh and zh["stub"]:
            gaps.append((en["file"], f"Chinese version unfinished: complete {d['id']}"))
    gh = os.environ.get("GITHUB_ACTIONS") == "true"
    for file, msg in gaps:
        print(f"::warning file={file}::{msg}" if gh else f"  translation: {file}: {msg}")
    if gaps:
        print(f"{len(gaps)} page(s) need translation work")


def main() -> int:
    build()
    return 0


if __name__ == "__main__":
    sys.exit(main())
