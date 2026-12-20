#!/usr/bin/env python3
"""Generate clean, static GitHub Pages routes for every write-up in the CTF manifest.

Usage:
    python3 scripts/build_ctf_kb.py
    python3 scripts/build_ctf_kb.py --check
"""
from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "assets" / "data" / "ctf-manifest.json"
TEMPLATE = ROOT / "scripts" / "templates" / "ctf-writeup-page.html"


def safe_route(value: str) -> PurePosixPath:
    route = PurePosixPath(value.lstrip("/"))
    if not route.parts or route.parts[0] != "ctfs" or ".." in route.parts:
        raise ValueError(f"Unsafe write-up route: {value!r}")
    return route


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check generated routes without writing files.")
    args = parser.parse_args()

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    template = TEMPLATE.read_text(encoding="utf-8")
    writeups = manifest.get("writeups", [])
    if not writeups:
        raise SystemExit("The CTF manifest contains no write-ups.")

    created = 0
    seen_routes: set[str] = set()
    for entry in writeups:
        route = safe_route(entry["route"])
        route_key = route.as_posix().rstrip("/")
        if route_key in seen_routes:
            raise SystemExit(f"Duplicate route in manifest: {route_key}")
        seen_routes.add(route_key)

        content_path = ROOT / entry["contentPath"]
        if not content_path.is_file():
            raise SystemExit(f"Missing Markdown source: {entry['contentPath']}")

        page = template.replace("{{WRITEUP_ID}}", html.escape(entry["id"], quote=True))
        target = ROOT / route / "index.html"
        if args.check:
            if not target.is_file() or target.read_text(encoding="utf-8") != page:
                raise SystemExit(f"Generated page is stale or missing: {route_key}/index.html")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(page, encoding="utf-8")
        created += 1

    print(f"{'Checked' if args.check else 'Generated'} {created} static CTF write-up routes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
