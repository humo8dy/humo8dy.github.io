#!/usr/bin/env python3
"""Structural regression checks for the generated CTF Knowledge Base."""
from __future__ import annotations

import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "assets/data/ctf-manifest.json"
WRITEUP_SCRIPT = ROOT / "assets/js/ctf-writeup.js"


class PageInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.toc_targets: list[str] = []
        self.article_depth = 0
        self.article_text: list[str] = []
        self.article_scripts = 0
        self.article_headings = 0
        self.images: list[str] = []
        self.canonical: str | None = None
        self.h1_count = 0
        self._inside_article = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if values.get("id"):
            self.ids.add(values["id"])
        if tag == "a" and values.get("data-target-id"):
            self.toc_targets.append(values["data-target-id"])
        if tag == "link" and values.get("rel") == "canonical":
            self.canonical = values.get("href")
        if tag == "h1":
            self.h1_count += 1
        if tag == "article" and values.get("class") and "kb-article" in values["class"].split():
            self._inside_article = True
        if self._inside_article:
            if tag == "script":
                self.article_scripts += 1
            if tag in {"h2", "h3", "h4", "h5", "h6"}:
                self.article_headings += 1
        if tag == "img" and values.get("src"):
            self.images.append(values["src"])

    def handle_endtag(self, tag: str) -> None:
        if tag == "article" and self._inside_article:
            self._inside_article = False

    def handle_data(self, data: str) -> None:
        if self._inside_article:
            self.article_text.append(data)


def main() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    writeups = manifest.get("writeups", [])
    if not writeups:
        raise SystemExit("No write-ups found in manifest.")

    seen_ids: set[str] = set()
    seen_routes: set[str] = set()
    for entry in writeups:
        if entry["id"] in seen_ids:
            raise SystemExit(f"Duplicate id: {entry['id']}")
        if entry["route"] in seen_routes:
            raise SystemExit(f"Duplicate route: {entry['route']}")
        seen_ids.add(entry["id"])
        seen_routes.add(entry["route"])

        page_path = ROOT / entry["route"].lstrip("/") / "index.html"
        if not page_path.is_file():
            raise SystemExit(f"Missing generated page: {page_path}")
        page = page_path.read_text(encoding="utf-8")
        if "{{WRITEUP_" in page:
            raise SystemExit(f"Unresolved template placeholder: {page_path}")
        if "Loading the write-up" in page or "Open the source Markdown" in page:
            raise SystemExit(f"Write-up is not statically rendered: {page_path}")
        if "/assets/js/ctf-kb.js" in page:
            raise SystemExit(f"Write-up still depends on the explorer renderer: {page_path}")
        inspector = PageInspector()
        inspector.feed(page)
        if inspector.h1_count != 1:
            raise SystemExit(f"Expected one page H1 in {page_path}; found {inspector.h1_count}")
        if inspector.canonical != "https://humo8dy.github.io" + entry["route"]:
            raise SystemExit(f"Missing or incorrect canonical URL: {page_path}")
        if not inspector.article_text or not "".join(inspector.article_text).strip():
            raise SystemExit(f"Empty article body: {page_path}")
        if not inspector.article_headings:
            raise SystemExit(f"No rendered article headings: {page_path}")
        if inspector.article_scripts:
            raise SystemExit(f"Script element found inside article body: {page_path}")
        missing_targets = sorted(set(inspector.toc_targets) - inspector.ids)
        if missing_targets:
            raise SystemExit(f"Broken TOC targets in {page_path}: {missing_targets}")
        if len(inspector.toc_targets) != len(set(inspector.toc_targets)):
            raise SystemExit(f"Duplicate TOC targets in {page_path}")
        for image in inspector.images:
            parsed = urlsplit(image)
            if parsed.scheme or parsed.netloc:
                continue
            if image.startswith("/"):
                local_image = ROOT / unquote(parsed.path.lstrip("/"))
                if not local_image.is_file():
                    raise SystemExit(f"Broken local image in {page_path}: {image}")

    script = WRITEUP_SCRIPT.read_text(encoding="utf-8")
    for required in ("event.preventDefault()", "scrollIntoView", "data-target-id", "replaceState", "is-active"):
        if required not in script:
            raise SystemExit(f"Missing TOC behavior in ctf-writeup.js: {required}")
    if not (ROOT / "robots.txt").is_file() or not (ROOT / "sitemap.xml").is_file():
        raise SystemExit("robots.txt or sitemap.xml is missing.")

    print(f"Validated {len(writeups)} static CTF write-up pages, TOC anchors, metadata, and local images.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
