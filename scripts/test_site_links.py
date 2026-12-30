#!/usr/bin/env python3
"""Audit local links, static assets, and fragment targets across the published site."""
from __future__ import annotations

import posixpath
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE_HOST = "humo8dy.github.io"
HTML_FILES = {
    path.relative_to(ROOT).as_posix(): path
    for path in ROOT.rglob("*.html")
    if "scripts/templates" not in path.as_posix()
}


class References(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.references: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        element_id = values.get("id")
        if element_id:
            self.ids.add(element_id)
        name = values.get("name")
        if tag == "a" and name:
            self.ids.add(name)

        for attribute in ("href", "src", "poster"):
            value = values.get(attribute)
            if value:
                self.references.append((tag, value.strip()))


def resolve_local_path(source: str, raw_path: str) -> str:
    decoded = unquote(raw_path)
    if not decoded:
        return source
    if decoded.startswith("/"):
        candidate = posixpath.normpath(decoded.lstrip("/"))
    else:
        candidate = posixpath.normpath(posixpath.join(posixpath.dirname(source), decoded))
    if candidate in ("", "."):
        return "index.html"
    if candidate.endswith("/"):
        candidate += "index.html"
    return candidate


def main() -> int:
    parsed: dict[str, References] = {}
    for relative, path in HTML_FILES.items():
        parser = References()
        parser.feed(path.read_text(encoding="utf-8"))
        parsed[relative] = parser

    files = {
        path.relative_to(ROOT).as_posix()
        for path in ROOT.rglob("*")
        if path.is_file()
    }
    errors: list[str] = []
    checked = 0

    for source, parser in parsed.items():
        for tag, raw in parser.references:
            if not raw or raw.startswith(("#", "data:", "javascript:", "mailto:", "tel:")):
                if raw.startswith("#") and len(raw) > 1:
                    fragment = unquote(raw[1:])
                    if fragment not in parser.ids:
                        errors.append(f"{source}: missing same-page anchor #{fragment}")
                continue

            url = urlsplit(raw)
            if url.scheme and url.scheme not in ("http", "https", "file"):
                continue
            if url.netloc and url.hostname != SITE_HOST:
                continue

            target = resolve_local_path(source, url.path)
            checked += 1

            target_file = target if target in files else ""
            if not target_file and not posixpath.splitext(target)[1]:
                directory_index = posixpath.join(target, "index.html")
                if directory_index in files:
                    target_file = directory_index
                elif target + ".html" in files:
                    target_file = target + ".html"

            if not target_file:
                errors.append(f"{source}: broken local {tag} reference {raw!r} (resolved to {target!r})")
                continue

            if url.fragment and target_file in parsed:
                fragment = unquote(url.fragment)
                if fragment and fragment not in parsed[target_file].ids:
                    errors.append(f"{source}: missing anchor {raw!r} in {target_file}")

    if errors:
        print(f"Found {len(errors)} broken local links or anchors after checking {checked} references:")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"Validated {checked} local links, assets and anchors across {len(parsed)} HTML pages.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
