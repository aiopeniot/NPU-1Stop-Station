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
    projects/<name>/**.md          -> module "projects" (shared)

Usage:
    python3 scripts/build_site.py            # build into _site/
    python3 scripts/build_site.py --serve    # build, then serve on http://localhost:8000
"""

from __future__ import annotations

import argparse
import datetime as dt
import functools
import http.server
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_SRC = ROOT / "site"
OUT = ROOT / "_site"
CONTENT_DIRS = ("docs", "skills", "projects")
MAX_INDEX_CHARS = 30000
STUB_MIN_CHARS = 60  # docs with less real text than this are flagged "建设中"


def load_site_config() -> dict:
    return json.loads((SITE_SRC / "data" / "site.json").read_text(encoding="utf-8"))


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
    text = re.sub(r"[`*_|]+", " ", text)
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
    if top == "projects":
        return None, "projects"
    return None


def doc_title(rel: Path, heads: list[tuple[int, str]], platform: str | None, module_title: str) -> str:
    for level, text in heads:
        if level == 1 and text:
            return text
    if rel.name.lower() in ("readme.md", "readmd.md", "index.md"):
        if platform and rel.parent.name == platform:
            return f"{module_title} · 总览"
        return pretty_name(rel.parent.name)
    return pretty_name(rel.name)


def sort_key(doc: dict) -> tuple:
    name = Path(doc["path"]).name.lower()
    return (doc["module"], 0 if name in ("readme.md", "readmd.md", "index.md") else 1, doc["path"].count("/"), doc["path"])


def build() -> None:
    cfg = load_site_config()
    platform_ids = {p["id"] for p in cfg["platforms"]}
    module_titles = {m["id"]: m["title"] for m in cfg["modules"]}

    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SITE_SRC, OUT)
    (OUT / ".nojekyll").write_text("", encoding="utf-8")

    dates = git_dates()
    docs, index = [], {}
    for top in CONTENT_DIRS:
        src = ROOT / top
        if not src.is_dir():
            continue
        shutil.copytree(src, OUT / "content" / top)
        for path in sorted(src.rglob("*.md")):
            rel = path.relative_to(ROOT)
            where = classify(rel, platform_ids)
            if where is None:
                continue
            md = path.read_text(encoding="utf-8", errors="replace")
            heads = headings_of(md)
            key = rel.as_posix()
            docs.append({
                "path": key,
                "platform": where[0],
                "module": where[1],
                "title": doc_title(rel, heads, where[0], module_titles.get(where[1], pretty_name(where[1]))),
                "headings": [h for lvl, h in heads if lvl in (2, 3)][:40],
                "stub": is_stub(md),
                "updated": dates.get(key, ""),
            })
            index[key] = strip_markdown(md)[:MAX_INDEX_CHARS]

    docs.sort(key=sort_key)
    manifest = {"generated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "docs": docs}
    (OUT / "data" / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "data" / "search-index.json").write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")

    stubs = sum(d["stub"] for d in docs)
    print(f"Built {OUT.relative_to(ROOT)}/ : {len(docs)} docs ({len(docs) - stubs} written, {stubs} stubs)")


def serve(port: int) -> None:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
    with http.server.ThreadingHTTPServer(("127.0.0.1", port), handler) as httpd:
        print(f"Serving on http://localhost:{port}  (Ctrl+C to stop)")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--serve", action="store_true", help="serve _site/ after building")
    ap.add_argument("--port", type=int, default=8000)
    args = ap.parse_args()
    build()
    if args.serve:
        serve(args.port)
    return 0


if __name__ == "__main__":
    sys.exit(main())
